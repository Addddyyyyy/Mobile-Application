from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("document-types", views.DocumentTypeViewSet, basename="document-type")
router.register("requests", views.RequestViewSet, basename="request")
router.register("notifications", views.NotificationViewSet, basename="notification")

urlpatterns = [
    path("attachments/<int:pk>/download/", views.AttachmentDownloadView.as_view(), name="api-attachment-download"),
    path("reports/summary/", views.ReportSummaryView.as_view(), name="api-report-summary"),
    path("", include(router.urls)),
]
