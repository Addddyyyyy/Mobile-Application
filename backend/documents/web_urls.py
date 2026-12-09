from django.contrib.auth import views as auth_views
from django.urls import path

from . import web_views as v

urlpatterns = [
    path("", v.dashboard, name="dashboard"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("requests/", v.request_list, name="request-list"),
    path("requests/<int:pk>/", v.request_detail, name="request-detail"),
    path("attachments/<int:pk>/", v.attachment_download, name="attachment-download"),
    path("reports/", v.reports, name="reports"),
    path("reports/export.csv", v.reports_csv, name="reports-csv"),
]
