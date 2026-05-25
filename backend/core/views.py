from django.db.models import Count, Sum
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import EmissionRecord, SourceType
from .serializers import EmissionRecordSerializer, SourceTypeSerializer


class TenantScopedViewSetMixin:
    tenant_field = "tenant"

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(**{self.tenant_field: self.request.user.tenant})


class SourceTypeViewSet(TenantScopedViewSetMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = SourceTypeSerializer
    queryset = SourceType.objects.all()


class EmissionRecordViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    serializer_class = EmissionRecordSerializer
    queryset = EmissionRecord.objects.select_related("tenant", "source_type", "created_by", "modified_by")
    http_method_names = ["get", "post", "patch", "put", "head", "options"]

    def get_queryset(self):
        queryset = super().get_queryset()
        approved = self.request.query_params.get("approved")
        if approved is not None:
            queryset = queryset.filter(approved=approved.lower() in ["true", "1", "yes"])
        return queryset

    def perform_create(self, serializer):
        serializer.save(
            tenant=self.request.user.tenant,
            created_by=self.request.user,
            modified_by=self.request.user,
        )

    def perform_update(self, serializer):
        serializer.save(modified_by=self.request.user)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        records = self.get_queryset()
        by_source = (
            records.values("source_type__name")
            .annotate(count=Count("id"), total_kg=Sum("normalized_amount"))
            .order_by("source_type__name")
        )
        by_scope = (
            records.values("scope_category")
            .annotate(count=Count("id"), total_kg=Sum("normalized_amount"))
            .order_by("scope_category")
        )
        return Response({"by_source": list(by_source), "by_scope": list(by_scope)})

