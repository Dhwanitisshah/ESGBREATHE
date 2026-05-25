from rest_framework import serializers

from .models import EmissionRecord, SourceType


class SourceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SourceType
        fields = ["id", "name", "description"]


class EmissionRecordSerializer(serializers.ModelSerializer):
    source_type_name = serializers.CharField(source="source_type.name", read_only=True)

    class Meta:
        model = EmissionRecord
        fields = [
            "id",
            "source_type",
            "source_type_name",
            "scope_category",
            "raw_amount",
            "raw_units",
            "normalized_amount",
            "normalized_units",
            "timestamp",
            "approved",
            "modified_at",
        ]
        read_only_fields = ["modified_at", "source_type_name"]

    def validate_source_type(self, value):
        request = self.context["request"]
        if value.tenant_id != request.user.tenant_id:
            raise serializers.ValidationError("Source type does not belong to your tenant.")
        return value

