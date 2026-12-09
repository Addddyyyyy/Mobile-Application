from django.http import FileResponse
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsStaffRole, IsStudent

from . import services
from .models import Attachment, DocumentRequest, DocumentType, Notification, Status
from .serializers import (AssignSerializer, AttachmentUploadSerializer, DocumentTypeSerializer,
                          HistorySerializer, NotificationSerializer, ReleaseInputSerializer,
                          RequestCreateSerializer, RequestDetailSerializer, RequestListSerializer,
                          TransitionSerializer)


class DocumentTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """Document catalog with requirements and guidelines."""
    permission_classes = [AllowAny]
    queryset = DocumentType.objects.filter(is_active=True)
    serializer_class = DocumentTypeSerializer
    pagination_class = None


class RequestViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                     mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = DocumentRequest.objects.none()
    filterset_fields = ["status", "document_type"]
    search_fields = ["request_number", "purpose", "student__student_id",
                     "student__first_name", "student__last_name"]
    ordering_fields = ["created_at", "updated_at", "status"]

    def get_permissions(self):
        if self.action in ("create", "attachments"):
            return [IsAuthenticated(), IsStudent()]
        if self.action in ("transition", "assign", "release"):
            return [IsAuthenticated(), IsStaffRole()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        return RequestListSerializer if self.action == "list" else RequestDetailSerializer

    def get_queryset(self):
        qs = DocumentRequest.objects.select_related("student", "document_type", "assigned_to", "release")
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return qs.none()
        if self.action != "list":
            qs = qs.prefetch_related("attachments", "history__actor")
        user = self.request.user
        if not user.is_staff_role:
            return qs.filter(student=user)  # object-level isolation: students see only their own
        if self.request.query_params.get("assigned") == "me":
            qs = qs.filter(assigned_to=user)
        return qs

    def _detail(self, obj):
        obj = self.get_queryset().get(pk=obj.pk)
        return RequestDetailSerializer(obj, context=self.get_serializer_context()).data

    @extend_schema(request={"multipart/form-data": RequestCreateSerializer}, responses={201: RequestDetailSerializer})
    def create(self, request, *args, **kwargs):
        serializer = RequestCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        obj = services.create_request(request.user, data["document_type"], data["copies"], data["purpose"],
                                      files=request.FILES.getlist("attachments"))
        return Response(self._detail(obj), status=status.HTTP_201_CREATED)

    @extend_schema(request={"multipart/form-data": AttachmentUploadSerializer}, responses=RequestDetailSerializer)
    @action(detail=True, methods=["post"])
    def attachments(self, request, pk=None):
        obj = self.get_object()
        obj = services.add_attachments(obj, request.user, request.FILES.getlist("attachments"))
        return Response(self._detail(obj), status=status.HTTP_201_CREATED)

    @extend_schema(request=TransitionSerializer, responses=RequestDetailSerializer)
    @action(detail=True, methods=["post"])
    def transition(self, request, pk=None):
        obj = self.get_object()
        s = TransitionSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        services.change_status(obj, request.user, s.validated_data["status"], s.validated_data.get("note", ""))
        return Response(self._detail(obj))

    @extend_schema(request=AssignSerializer, responses=RequestDetailSerializer)
    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        obj = self.get_object()
        s = AssignSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        services.assign_request(obj, request.user, s.validated_data["assignee"])
        return Response(self._detail(obj))

    @extend_schema(request=ReleaseInputSerializer, responses=RequestDetailSerializer)
    @action(detail=True, methods=["post"])
    def release(self, request, pk=None):
        obj = self.get_object()
        s = ReleaseInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        services.change_status(obj, request.user, Status.RELEASED, s.validated_data.get("note", ""),
                               release_data=s.validated_data)
        return Response(self._detail(obj))

    @extend_schema(responses=HistorySerializer(many=True))
    @action(detail=True, methods=["get"], pagination_class=None)
    def history(self, request, pk=None):
        obj = self.get_object()
        return Response(HistorySerializer(obj.history.all(), many=True).data)


def attachment_for(user, pk):
    att = get_object_or_404(Attachment.objects.select_related("request"), pk=pk)
    if not user.is_staff_role and att.request.student_id != user.id:
        raise PermissionDenied("You do not have access to this file.")
    return att


def file_response(att):
    return FileResponse(att.file.open("rb"), content_type=att.content_type or "application/octet-stream",
                        filename=att.original_name)


class AttachmentDownloadView(APIView):
    @extend_schema(responses={200: bytes})
    def get(self, request, pk):
        return file_response(attachment_for(request.user, pk))


class NotificationViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Notification.objects.none()
    serializer_class = NotificationSerializer
    filterset_fields = ["is_read"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return Notification.objects.none()
        return Notification.objects.filter(user=self.request.user)

    @extend_schema(request=None, responses=NotificationSerializer)
    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        n = self.get_object()
        n.is_read = True
        n.save(update_fields=["is_read"])
        return Response(NotificationSerializer(n).data)

    @extend_schema(request=None, responses={200: dict})
    @action(detail=False, methods=["post"], url_path="read-all")
    def read_all(self, request):
        updated = self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({"updated": updated})


class ReportSummaryView(APIView):
    permission_classes = [IsAuthenticated, IsStaffRole]

    @extend_schema(responses={200: dict})
    def get(self, request):
        return Response(services.build_summary())
