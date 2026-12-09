"""Business rules shared by the REST API and the Django web interface."""
from datetime import timedelta

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F
from django.db.models.functions import TruncMonth
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from accounts.models import User

from .models import (Attachment, DocumentRequest, Notification, ReleaseRecord, Status, StatusHistory)
from .validators import validate_upload

TRANSITIONS = {
    Status.SUBMITTED: [Status.UNDER_VERIFICATION, Status.REJECTED],
    Status.UNDER_VERIFICATION: [Status.FOR_PROCESSING, Status.REJECTED],
    Status.FOR_PROCESSING: [Status.READY_FOR_RELEASE],
    Status.READY_FOR_RELEASE: [Status.RELEASED],
    Status.RELEASED: [],
    Status.REJECTED: [],
}
FINAL = (Status.RELEASED, Status.REJECTED)


def can_act(user, req):
    """Staff may act on unassigned requests or their own; admins on anything."""
    if not user.is_staff_role:
        return False
    if user.role == User.Role.ADMIN:
        return True
    return req.assigned_to_id in (None, user.id)


def allowed_transitions(user, req):
    if not can_act(user, req):
        return []
    return [s.value for s in TRANSITIONS[req.status]]


def notify(user, req, message):
    Notification.objects.create(user=user, request=req, message=message[:300])


def check_files(files):
    for f in files:
        try:
            validate_upload(f)
        except DjangoValidationError as exc:
            raise ValidationError({"attachments": exc.messages})


def _save_attachments(req, files, user):
    for f in files:
        Attachment.objects.create(request=req, file=f, original_name=f.name[:255],
                                  content_type=getattr(f, "content_type", "") or "",
                                  size=f.size, uploaded_by=user)


@transaction.atomic
def create_request(student, document_type, copies, purpose, files=()):
    check_files(files)
    req = DocumentRequest.objects.create(student=student, document_type=document_type, copies=copies,
                                         purpose=purpose, request_number=f"TMP-{timezone.now().timestamp()}")
    req.request_number = f"DR-{req.created_at:%Y}-{req.pk:06d}"
    req.save(update_fields=["request_number"])
    _save_attachments(req, files, student)
    StatusHistory.objects.create(request=req, from_status="", to_status=Status.SUBMITTED, actor=student,
                                 note="Request submitted.")
    notify(student, req, f"{req.request_number} was submitted successfully.")
    for staff in User.objects.filter(role=User.Role.RECORDS, is_active=True):
        notify(staff, req, f"New request {req.request_number} from {student.display_name}.")
    return req


@transaction.atomic
def add_attachments(req, user, files):
    req = DocumentRequest.objects.select_for_update().get(pk=req.pk)
    if req.status not in (Status.SUBMITTED, Status.UNDER_VERIFICATION):
        raise ValidationError({"detail": "Attachments can only be added while the request is being verified."})
    if not files:
        raise ValidationError({"attachments": ["Select at least one file."]})
    check_files(files)
    _save_attachments(req, files, user)
    StatusHistory.objects.create(request=req, from_status=req.status, to_status=req.status, actor=user,
                                 note=f"{len(files)} attachment(s) added.")
    return req


@transaction.atomic
def assign_request(req, actor, assignee):
    if not actor.is_staff_role:
        raise PermissionDenied("Only staff can assign requests.")
    if assignee.role not in (User.Role.RECORDS, User.Role.ADMIN):
        raise ValidationError({"assignee": ["Assignee must be records personnel."]})
    if actor.role == User.Role.RECORDS and assignee.id != actor.id:
        raise PermissionDenied("Records personnel can only assign requests to themselves.")
    req = DocumentRequest.objects.select_for_update().get(pk=req.pk)
    if req.status in FINAL:
        raise ValidationError({"detail": "Closed requests cannot be reassigned."})
    if not can_act(actor, req):
        raise PermissionDenied("This request is assigned to another staff member.")
    req.assigned_to = assignee
    req.save(update_fields=["assigned_to", "updated_at"])
    StatusHistory.objects.create(request=req, from_status=req.status, to_status=req.status, actor=actor,
                                 note=f"Assigned to {assignee.display_name}.")
    if assignee.id != actor.id:
        notify(assignee, req, f"{req.request_number} was assigned to you.")
    return req


STUDENT_MESSAGES = {
    Status.UNDER_VERIFICATION: "{n} is now under verification.",
    Status.FOR_PROCESSING: "{n} passed verification and is being processed.",
    Status.READY_FOR_RELEASE: "{n} is ready for release. Check the release instructions.",
    Status.RELEASED: "{n} has been released.",
    Status.REJECTED: "{n} was rejected. See the reason in the request details.",
}


@transaction.atomic
def change_status(req, actor, to_status, note="", release_data=None):
    if not actor.is_staff_role:
        raise PermissionDenied("Only staff can change request status.")
    req = DocumentRequest.objects.select_for_update().get(pk=req.pk)
    if not can_act(actor, req):
        raise PermissionDenied("This request is assigned to another staff member.")
    to_status = Status(to_status)
    if to_status not in TRANSITIONS[req.status]:
        allowed = ", ".join(s.label for s in TRANSITIONS[req.status]) or "none (request is closed)"
        raise ValidationError({"status": [f"Cannot move from '{req.get_status_display()}' to "
                                          f"'{to_status.label}'. Allowed: {allowed}."]})
    note = (note or "").strip()
    if to_status == Status.REJECTED:
        if not note:
            raise ValidationError({"note": ["A rejection reason is required."]})
        req.rejection_reason = note
    if to_status == Status.UNDER_VERIFICATION and req.assigned_to_id is None:
        req.assigned_to = actor
    if to_status == Status.FOR_PROCESSING and req.assigned_to_id is None:
        raise ValidationError({"status": ["Assign the request to a staff member before processing."]})
    if to_status == Status.RELEASED:
        if not release_data:
            raise ValidationError({"detail": "Release details are required to release a document."})
        ReleaseRecord.objects.create(request=req, released_at=timezone.now(), released_by=actor, **release_data)

    old = req.status
    req.status = to_status
    req.save()
    StatusHistory.objects.create(request=req, from_status=old, to_status=to_status, actor=actor, note=note)
    notify(req.student, req, STUDENT_MESSAGES[to_status].format(n=req.request_number))
    return req


def build_summary():
    qs = DocumentRequest.objects.all()
    by_status = {s.value: 0 for s in Status}
    for status_value, count in qs.values_list("status").annotate(c=Count("id")):
        by_status[status_value] = count
    turnaround = qs.filter(status=Status.RELEASED).aggregate(
        avg=Avg(ExpressionWrapper(F("release__released_at") - F("created_at"), output_field=DurationField())))["avg"]
    since = timezone.now() - timedelta(days=183)
    monthly = (qs.filter(created_at__gte=since).annotate(m=TruncMonth("created_at"))
               .values("m").annotate(count=Count("id")).order_by("m"))
    return {
        "total": qs.count(),
        "by_status": by_status,
        "pending_queue": by_status["submitted"] + by_status["under_verification"] + by_status["for_processing"],
        "completed": by_status["released"],
        "rejected": by_status["rejected"],
        "avg_turnaround_hours": round(turnaround.total_seconds() / 3600, 2) if turnaround else None,
        "by_document_type": list(qs.values(name=F("document_type__name")).annotate(count=Count("id")).order_by("-count")),
        "monthly": [{"month": row["m"].strftime("%Y-%m"), "count": row["count"]} for row in monthly],
    }
