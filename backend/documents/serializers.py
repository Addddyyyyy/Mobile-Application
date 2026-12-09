from rest_framework import serializers
from rest_framework.reverse import reverse
from drf_spectacular.utils import extend_schema_field

from accounts.models import User

from . import services
from .models import (Attachment, DocumentRequest, DocumentType, Notification, ReleaseRecord, Status, StatusHistory)


class DocumentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentType
        fields = ["id", "name", "description", "requirements", "guidelines",
                  "release_instructions", "fee", "processing_days"]


class AttachmentSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = Attachment
        fields = ["id", "original_name", "content_type", "size", "uploaded_at", "download_url"]

    def get_download_url(self, obj) -> str:
        return reverse("api-attachment-download", args=[obj.pk], request=self.context.get("request"))


class HistorySerializer(serializers.ModelSerializer):
    actor_name = serializers.SerializerMethodField()

    class Meta:
        model = StatusHistory
        fields = ["id", "from_status", "to_status", "actor_name", "note", "created_at"]

    def get_actor_name(self, obj) -> str:
        return obj.actor.display_name if obj.actor else "System"


class ReleaseSerializer(serializers.ModelSerializer):
    released_by_name = serializers.SerializerMethodField()
    delivery_method_display = serializers.CharField(source="get_delivery_method_display", read_only=True)

    class Meta:
        model = ReleaseRecord
        fields = ["released_at", "recipient_name", "delivery_method", "delivery_method_display",
                  "released_by_name", "note"]

    def get_released_by_name(self, obj) -> str:
        return obj.released_by.display_name if obj.released_by else ""


class RequestCreateSerializer(serializers.Serializer):
    document_type = serializers.PrimaryKeyRelatedField(queryset=DocumentType.objects.filter(is_active=True))
    copies = serializers.IntegerField(min_value=1, max_value=10)
    purpose = serializers.CharField(max_length=255)
    attachments = serializers.ListField(child=serializers.FileField(), required=False, write_only=True)


class RequestListSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.display_name", read_only=True)
    student_id = serializers.CharField(source="student.student_id", read_only=True)
    document_type_name = serializers.CharField(source="document_type.name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    assigned_to_name = serializers.SerializerMethodField()

    class Meta:
        model = DocumentRequest
        fields = ["id", "request_number", "student_name", "student_id", "document_type_name", "copies",
                  "purpose", "status", "status_display", "assigned_to_name", "created_at", "updated_at"]

    def get_assigned_to_name(self, obj) -> str:
        return obj.assigned_to.display_name if obj.assigned_to else ""


class RequestDetailSerializer(RequestListSerializer):
    document_type = DocumentTypeSerializer(read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)
    history = HistorySerializer(many=True, read_only=True)
    release = serializers.SerializerMethodField()
    allowed_transitions = serializers.SerializerMethodField()

    class Meta(RequestListSerializer.Meta):
        fields = RequestListSerializer.Meta.fields + [
            "document_type", "rejection_reason", "attachments", "history", "release", "allowed_transitions"]

    @extend_schema_field(ReleaseSerializer)
    def get_release(self, obj):
        rel = getattr(obj, "release", None)
        return ReleaseSerializer(rel).data if rel else None

    def get_allowed_transitions(self, obj) -> list[str]:
        return services.allowed_transitions(self.context["request"].user, obj)


class TransitionSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[s for s in Status.choices if s[0] != Status.RELEASED])
    note = serializers.CharField(required=False, allow_blank=True, max_length=1000)


class AssignSerializer(serializers.Serializer):
    assignee = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(is_active=True))


class ReleaseInputSerializer(serializers.Serializer):
    recipient_name = serializers.CharField(max_length=150)
    delivery_method = serializers.ChoiceField(choices=ReleaseRecord.Method.choices)
    note = serializers.CharField(required=False, allow_blank=True, max_length=1000)


class AttachmentUploadSerializer(serializers.Serializer):
    attachments = serializers.ListField(child=serializers.FileField())


class NotificationSerializer(serializers.ModelSerializer):
    request_id = serializers.IntegerField(read_only=True)

    class Meta:
        model = Notification
        fields = ["id", "request_id", "message", "is_read", "created_at"]
