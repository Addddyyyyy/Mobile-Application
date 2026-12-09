# from django.contrib import admin
# from django.urls import include, path
# from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

# urlpatterns = [
#     path("django-admin/", admin.site.urls),
#     path("api/auth/", include("accounts.urls")),
#     path("api/", include("documents.api_urls")),
#     path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
#     path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
#     path("", include("documents.web_urls")),
# ]

from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("django-admin/", RedirectView.as_view(url="/admin/", query_string=True)),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("documents.api_urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("", include("documents.web_urls")),
]
