import csv
import json
from datetime import datetime, time
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import EmissionRecord, SourceType

from .normalization import normalize_sap_fuel, normalize_travel_emission, normalize_utility_energy


SAMPLE_DATA_DIR = Path(__file__).resolve().parent.parent / "sample_data"


def parse_date(value):
    parsed = datetime.strptime(value.strip(), "%Y-%m-%d")
    return timezone.make_aware(datetime.combine(parsed.date(), time.min))


def get_source_type(tenant, name):
    source_type, _ = SourceType.objects.get_or_create(tenant=tenant, name=name)
    return source_type


class CsvUploadMixin:
    parser_classes = [MultiPartParser, FormParser]

    def get_uploaded_text(self, request):
        upload = request.FILES.get("file")
        if upload is None:
            return None, Response({"detail": "Upload a CSV file using the 'file' form field."}, status=400)
        return upload.read().decode("utf-8-sig"), None


class SapUploadView(CsvUploadMixin, APIView):
    def post(self, request):
        csv_text, error = self.get_uploaded_text(request)
        if error:
            return error

        source_type = get_source_type(request.user.tenant, "SAP")
        reader = csv.DictReader(csv_text.splitlines(), delimiter=";")
        created = 0
        errors = []

        for row_number, row in enumerate(reader, start=2):
            try:
                fuel_type = row["FuelType"]
                raw_volume = Decimal(row.get("Volume_L") or row.get("Volume_Gal"))
                raw_units = "L" if row.get("Volume_L") else "gal"
                normalized_amount, normalized_units = normalize_sap_fuel(fuel_type, raw_volume, raw_units)
                EmissionRecord.objects.create(
                    tenant=request.user.tenant,
                    source_type=source_type,
                    scope_category="Scope 1",
                    raw_amount=raw_volume,
                    raw_units=raw_units,
                    normalized_amount=normalized_amount,
                    normalized_units=normalized_units,
                    timestamp=parse_date(row["Date"]),
                    created_by=request.user,
                    modified_by=request.user,
                )
                created += 1
            except (KeyError, InvalidOperation, ValueError) as exc:
                errors.append({"row": row_number, "error": str(exc)})

        response_status = status.HTTP_201_CREATED if not errors else status.HTTP_207_MULTI_STATUS
        return Response({"created": created, "errors": errors}, status=response_status)


class UtilityUploadView(CsvUploadMixin, APIView):
    def post(self, request):
        csv_text, error = self.get_uploaded_text(request)
        if error:
            return error

        source_type = get_source_type(request.user.tenant, "Utility")
        reader = csv.DictReader(csv_text.splitlines())
        created = 0
        errors = []

        for row_number, row in enumerate(reader, start=2):
            try:
                energy_kwh = Decimal(row["Energy_kWh"])
                normalized_amount, normalized_units = normalize_utility_energy(energy_kwh)
                EmissionRecord.objects.create(
                    tenant=request.user.tenant,
                    source_type=source_type,
                    scope_category="Scope 2",
                    raw_amount=energy_kwh,
                    raw_units="kWh",
                    normalized_amount=normalized_amount,
                    normalized_units=normalized_units,
                    timestamp=parse_date(row["EndDate"]),
                    created_by=request.user,
                    modified_by=request.user,
                )
                created += 1
            except (KeyError, InvalidOperation, ValueError) as exc:
                errors.append({"row": row_number, "error": str(exc)})

        response_status = status.HTTP_201_CREATED if not errors else status.HTTP_207_MULTI_STATUS
        return Response({"created": created, "errors": errors}, status=response_status)


class FetchTravelView(APIView):
    def get(self, request):
        source_type = get_source_type(request.user.tenant, "Travel")
        sample_path = SAMPLE_DATA_DIR / "sample_travel.json"
        trips = json.loads(sample_path.read_text(encoding="utf-8"))
        created = 0

        for trip in trips:
            normalized_amount, normalized_units = normalize_travel_emission(trip["CO2_emission_kg"])
            raw_metric = trip.get("distance_km", trip.get("nights", trip["CO2_emission_kg"]))
            raw_units = "km" if "distance_km" in trip else "nights" if "nights" in trip else "kgCO2e"
            EmissionRecord.objects.create(
                tenant=request.user.tenant,
                source_type=source_type,
                scope_category="Scope 3",
                raw_amount=Decimal(str(raw_metric)),
                raw_units=raw_units,
                normalized_amount=normalized_amount,
                normalized_units=normalized_units,
                timestamp=parse_date(trip["date"]),
                created_by=request.user,
                modified_by=request.user,
            )
            created += 1

        return Response({"created": created}, status=status.HTTP_201_CREATED)

