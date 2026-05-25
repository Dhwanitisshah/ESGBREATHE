from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from accounts.views import LoginView, LogoutView, MeView
from core.views import EmissionRecordViewSet, SourceTypeViewSet
from ingest.views import FetchTravelView, SapUploadView, UtilityUploadView

router = DefaultRouter()
router.register(r"emissions", EmissionRecordViewSet, basename="emission")
router.register(r"source-types", SourceTypeViewSet, basename="source-type")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/login/", LoginView.as_view(), name="api-login"),
    path("api/auth/logout/", LogoutView.as_view(), name="api-logout"),
    path("api/auth/me/", MeView.as_view(), name="api-me"),
    path("api/sap_upload/", SapUploadView.as_view(), name="sap-upload"),
    path("api/utility_upload/", UtilityUploadView.as_view(), name="utility-upload"),
    path("api/fetch_travel/", FetchTravelView.as_view(), name="fetch-travel"),
    path("api/", include(router.urls)),
]

