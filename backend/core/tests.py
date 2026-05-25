from decimal import Decimal

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.models import Tenant, User
from core.models import EmissionRecord, SourceType
from ingest.normalization import normalize_sap_fuel


@pytest.fixture
def tenant_user(db):
    tenant = Tenant.objects.create(name="Acme", domain="acme.test")
    user = User.objects.create_user(username="analyst", password="pass", tenant=tenant)
    return tenant, user


@pytest.fixture
def other_tenant_user(db):
    tenant = Tenant.objects.create(name="Globex", domain="globex.test")
    user = User.objects.create_user(username="globex", password="pass", tenant=tenant)
    return tenant, user


@pytest.fixture
def client_for(tenant_user):
    _, user = tenant_user
    client = APIClient()
    client.force_authenticate(user=user)
    return client


def create_record(tenant, user, amount="10.0"):
    source = SourceType.objects.create(tenant=tenant, name="SAP")
    return EmissionRecord.objects.create(
        tenant=tenant,
        source_type=source,
        scope_category="Scope 1",
        raw_amount=Decimal(amount),
        raw_units="L",
        normalized_amount=Decimal(amount),
        normalized_units="kgCO2e",
        timestamp="2026-01-01T00:00:00Z",
        created_by=user,
        modified_by=user,
    )


@pytest.mark.django_db
def test_model_creation(tenant_user):
    tenant, user = tenant_user
    record = create_record(tenant, user, "12.5")
    assert record.tenant == tenant
    assert record.source_type.name == "SAP"
    assert record.approved is False


@pytest.mark.django_db
def test_multi_tenant_isolation(client_for, tenant_user, other_tenant_user):
    tenant, user = tenant_user
    other_tenant, other_user = other_tenant_user
    create_record(tenant, user, "10")
    create_record(other_tenant, other_user, "20")

    response = client_for.get(reverse("emission-list"))

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["raw_amount"] == "10.000"


@pytest.mark.django_db
def test_sap_upload_creates_normalized_records(client_for):
    csv_data = "Date;PlantCode;FuelType;Volume_L\n2026-01-15;P1;diesel;10\n"
    upload = SimpleUploadedFile("sap.csv", csv_data.encode("utf-8"), content_type="text/csv")

    response = client_for.post(reverse("sap-upload"), {"file": upload}, format="multipart")

    assert response.status_code == 201
    assert EmissionRecord.objects.count() == 1
    record = EmissionRecord.objects.get()
    assert record.source_type.name == "SAP"
    assert record.normalized_amount == Decimal("26.800")
    assert record.normalized_units == "kgCO2e"


@pytest.mark.django_db
def test_utility_upload_creates_records(client_for):
    csv_data = "StartDate,EndDate,Energy_kWh\n2026-01-01,2026-01-31,12500\n"
    upload = SimpleUploadedFile("utility.csv", csv_data.encode("utf-8"), content_type="text/csv")

    response = client_for.post(reverse("utility-upload"), {"file": upload}, format="multipart")

    assert response.status_code == 201
    record = EmissionRecord.objects.get()
    assert record.source_type.name == "Utility"
    assert record.scope_category == "Scope 2"
    assert record.normalized_amount == Decimal("12500.000")


@pytest.mark.django_db
def test_travel_fetch_creates_scope_three_records(client_for):
    response = client_for.get(reverse("fetch-travel"))

    assert response.status_code == 201
    assert EmissionRecord.objects.count() == 3
    assert set(EmissionRecord.objects.values_list("scope_category", flat=True)) == {"Scope 3"}


def test_normalization_logic_for_diesel_liters():
    amount, units = normalize_sap_fuel("diesel", Decimal("10"), "L")

    assert amount == Decimal("26.80")
    assert units == "kgCO2e"
