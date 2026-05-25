from decimal import Decimal

# Prototype factors. In production these should be versioned by geography,
# time period, fuel grade, and calculation methodology.
DIESEL_KG_CO2_PER_LITER = Decimal("2.68")
GALLON_TO_LITER = Decimal("3.78541")


def normalize_sap_fuel(fuel_type, volume, unit):
    raw_volume = Decimal(str(volume))
    normalized_volume_liters = raw_volume * GALLON_TO_LITER if unit.lower() in ["gal", "gallon", "gallons"] else raw_volume

    if fuel_type.lower() == "diesel":
        return normalized_volume_liters * DIESEL_KG_CO2_PER_LITER, "kgCO2e"

    # Fallback keeps unknown fuels in liters until a real factor is configured.
    return normalized_volume_liters, "L"


def normalize_utility_energy(energy_kwh):
    return Decimal(str(energy_kwh)), "kWh"


def normalize_travel_emission(co2_emission_kg):
    return Decimal(str(co2_emission_kg)), "kgCO2e"

