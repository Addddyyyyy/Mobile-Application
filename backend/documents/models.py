from django.conf import settings
from django.db import models

from .validators import attachment_upload_path


class Status(models.TextChoices):
    SUBMITTED = "submitted", "Submitted"
    UNDER_VERIFICATION = "under_verification", "Under Verification"
    FOR_PROCESSING = "for_processing", "For Processing"
    READY_FOR_RELEASE = "ready_for_release", "Ready for Release"
    RELEASED = "released", "Released"
    REJECTED = "rejected", "Rejected"


class DocumentType(models.Model):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    requirements = models.TextField(blank=True, help_text="One requirement per line.")
    guidelines = models.TextField(blank=True)
    release_instructions = models.TextField(blank=True)
    fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    processing_days = models.PositiveSmallIntegerField(default=3)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class DocumentRequest(models.Model):
    request_number = models.CharField(max_length=30, unique=True, editable=False)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="document_requests")
    document_type = models.ForeignKey(DocumentType, on_delete=models.PROTECT, related_name="requests")
    copies = models.PositiveSmallIntegerField(default=1)
    purpose = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED, db_index=True)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name="assigned_requests")
    rejection_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(condition=models.Q(copies__gte=1, copies__lte=10), name="copies_between_1_and_10"),
        ]

    def __str__(self):
        return self.request_number

    @property
    def badge_class(self):
        return {
            Status.SUBMITTED: "secondary", Status.UNDER_VERIFICATION: "info",
            Status.FOR_PROCESSING: "primary", Status.READY_FOR_RELEASE: "warning",
            Status.RELEASED: "success", Status.REJECTED: "danger",
        }.get(self.status, "secondary")


class Attachment(models.Model):
    request = models.ForeignKey(DocumentRequest, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to=attachment_upload_path)
    original_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100, blank=True)
    size = models.PositiveIntegerField(default=0)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["uploaded_at"]


class StatusHistory(models.Model):
    """Append-only audit trail: every status change and assignment."""
    request = models.ForeignKey(DocumentRequest, on_delete=models.CASCADE, related_name="history")
    from_status = models.CharField(max_length=20, blank=True, choices=Status.choices)
    to_status = models.CharField(max_length=20, choices=Status.choices)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        verbose_name_plural = "status history"


class ReleaseRecord(models.Model):
    class Method(models.TextChoices):
        PICKUP = "pickup", "Pick-up at Records Office"
        COURIER = "courier", "Courier"
        EMAIL = "email", "Email (electronic copy)"

    request = models.OneToOneField(DocumentRequest, on_delete=models.CASCADE, related_name="release")
    released_at = models.DateTimeField()
    recipient_name = models.CharField(max_length=150)
    delivery_method = models.CharField(max_length=10, choices=Method.choices)
    released_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    note = models.TextField(blank=True)


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    request = models.ForeignKey(DocumentRequest, null=True, blank=True, on_delete=models.CASCADE, related_name="+")
    message = models.CharField(max_length=300)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
