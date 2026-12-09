import csv
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework.exceptions import PermissionDenied, ValidationError

from accounts.models import User

from . import services
from .models import DocumentRequest, ReleaseRecord, Status
from .views import attachment_for, file_response


def staff_required(view):
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff_role:
            return HttpResponseForbidden("This area is for records personnel and administrators only.")
        return view(request, *args, **kwargs)
    return wrapper


def _flatten(detail):
    if isinstance(detail, dict):
        return [m for v in detail.values() for m in _flatten(v)]
    if isinstance(detail, (list, tuple)):
        return [m for v in detail for m in _flatten(v)]
    return [str(detail)]


@staff_required
def dashboard(request):
    summary = services.build_summary()
    queue = (DocumentRequest.objects.filter(status__in=[Status.SUBMITTED, Status.UNDER_VERIFICATION])
             .select_related("student", "document_type").order_by("created_at")[:10])
    mine = (DocumentRequest.objects.filter(assigned_to=request.user)
            .exclude(status__in=[Status.RELEASED, Status.REJECTED])
            .select_related("student", "document_type")[:10])
    return render(request, "documents/dashboard.html", {
        "summary": summary, "queue": queue, "mine": mine,
        "status_cards": [(s.label, summary["by_status"][s.value], s.value) for s in Status]})


@staff_required
def request_list(request):
    qs = DocumentRequest.objects.select_related("student", "document_type", "assigned_to")
    status = request.GET.get("status", "")
    q = request.GET.get("q", "").strip()
    if status:
        qs = qs.filter(status=status)
    if request.GET.get("mine"):
        qs = qs.filter(assigned_to=request.user)
    if q:
        qs = qs.filter(Q(request_number__icontains=q) | Q(student__student_id__icontains=q)
                       | Q(student__last_name__icontains=q) | Q(student__first_name__icontains=q))
    page = Paginator(qs, 15).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "documents/request_list.html", {
        "page": page, "statuses": Status.choices, "status": status, "q": q,
        "mine": request.GET.get("mine"), "querystring": params.urlencode()})


@staff_required
def request_detail(request, pk):
    obj = get_object_or_404(DocumentRequest.objects.select_related("student", "document_type", "assigned_to"), pk=pk)
    if request.method == "POST":
        action = request.POST.get("action")
        try:
            if action == "assign":
                assignee = get_object_or_404(User, pk=request.POST.get("assignee") or request.user.pk)
                services.assign_request(obj, request.user, assignee)
                messages.success(request, f"Assigned to {assignee.display_name}.")
            elif action == "transition":
                services.change_status(obj, request.user, request.POST.get("status"), request.POST.get("note", ""))
                messages.success(request, "Status updated.")
            elif action == "release":
                data = {"recipient_name": request.POST.get("recipient_name", "").strip(),
                        "delivery_method": request.POST.get("delivery_method", ""),
                        "note": request.POST.get("note", "")}
                if not data["recipient_name"] or data["delivery_method"] not in ReleaseRecord.Method.values:
                    raise ValidationError({"release": ["Recipient name and a valid delivery method are required."]})
                services.change_status(obj, request.user, Status.RELEASED, data["note"], release_data=data)
                messages.success(request, "Release recorded.")
        except (ValidationError, PermissionDenied) as exc:
            for msg in _flatten(exc.detail):
                messages.error(request, msg)
        except ValueError:
            messages.error(request, "Invalid status.")
        return redirect("request-detail", pk=pk)
    obj.refresh_from_db()
    transitions = [(s, Status(s).label) for s in services.allowed_transitions(request.user, obj)]
    return render(request, "documents/request_detail.html", {
        "r": obj, "attachments": obj.attachments.all(), "history": obj.history.select_related("actor"),
        "transitions": [t for t in transitions if t[0] != Status.RELEASED],
        "can_release": Status.RELEASED in [t[0] for t in transitions],
        "staff": User.objects.filter(role__in=["records", "admin"], is_active=True),
        "methods": ReleaseRecord.Method.choices, "release": getattr(obj, "release", None)})


@staff_required
def attachment_download(request, pk):
    return file_response(attachment_for(request.user, pk))


@staff_required
def reports(request):
    return render(request, "documents/reports.html", {"s": services.build_summary()})


@staff_required
def reports_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="document_requests.csv"'
    w = csv.writer(response)
    w.writerow(["Request No.", "Student ID", "Student", "Document", "Copies", "Status", "Assigned To",
                "Submitted", "Released"])
    for r in DocumentRequest.objects.select_related("student", "document_type", "assigned_to", "release"):
        rel = getattr(r, "release", None)
        w.writerow([r.request_number, r.student.student_id, r.student.display_name, r.document_type.name,
                    r.copies, r.get_status_display(), r.assigned_to.display_name if r.assigned_to else "",
                    r.created_at.strftime("%Y-%m-%d %H:%M"), rel.released_at.strftime("%Y-%m-%d %H:%M") if rel else ""])
    return response
