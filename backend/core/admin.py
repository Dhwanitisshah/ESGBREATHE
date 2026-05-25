from django.contrib import admin

from .models import EmissionRecord, SourceType


@admin.register(SourceType)
class SourceTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "tenant")
    list_filter = ("tenant",)


@admin.register(EmissionRecord)
class EmissionRecordAdmin(admin.ModelAdmin):
    list_display = ("tenant", "source_type", "scope_category", "normalized_amount", "normalized_units", "approved")
    list_filter = ("tenant", "source_type", "scope_category", "approved")
    search_fields = ("source_type__name", "scope_category")

