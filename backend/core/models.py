from django.conf import settings
from django.db import models

from accounts.models import Tenant


class SourceType(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="source_types")
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        unique_together = ("tenant", "name")
        ordering = ["name"]

    def __str__(self):
        return self.name


class EmissionRecord(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="emission_records")
    source_type = models.ForeignKey(SourceType, on_delete=models.PROTECT, related_name="emission_records")
    scope_category = models.CharField(max_length=50)
    raw_amount = models.DecimalField(max_digits=14, decimal_places=3)
    raw_units = models.CharField(max_length=50)
    normalized_amount = models.DecimalField(max_digits=14, decimal_places=3)
    normalized_units = models.CharField(max_length=50)
    timestamp = models.DateTimeField()
    approved = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_emission_records",
    )
    modified_at = models.DateTimeField(auto_now=True)
    modified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="modified_emission_records",
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-timestamp", "-id"]

    def __str__(self):
        return f"{self.source_type.name} {self.normalized_amount} {self.normalized_units}"

