from django.contrib import admin

from .models import Attachment, DocumentRequest, DocumentType, Notification, ReleaseRecord, StatusHistory


@admin.register(DocumentType)
class DocumentTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "fee", "processing_days", "is_active")
    list_filter = ("is_active",)


class AttachmentInline(admin.TabularInline):
    model = Attachment
    extra = 0
    readonly_fields = ("original_name", "size", "uploaded_by", "uploaded_at")


class HistoryInline(admin.TabularInline):
    model = StatusHistory
    extra = 0
    can_delete = False
    readonly_fields = ("from_status", "to_status", "actor", "note", "created_at")


@admin.register(DocumentRequest)
class DocumentRequestAdmin(admin.ModelAdmin):
    list_display = ("request_number", "student", "document_type", "status", "assigned_to", "created_at")
    list_filter = ("status", "document_type")
    search_fields = ("request_number", "student__username", "student__student_id")
    readonly_fields = ("request_number", "status", "assigned_to", "rejection_reason", "created_at", "updated_at")
    inlines = [AttachmentInline, HistoryInline]


admin.site.register(ReleaseRecord)
admin.site.register(Notification)
