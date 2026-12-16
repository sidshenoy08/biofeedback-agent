import uuid
import re
from difflib import SequenceMatcher

from django.utils.text import slugify

from ..models import Manufacturers, DeviceModels, SoftwareProducts, Measurements, DeviceMeasurements, SoftwareMeasurements


VALID_MEASUREMENT_DATA_TYPES = {
    "numeric",
    "categorical",
    "waveform",
    "event",
    "derived"
}

VALID_CAPABILITY_LEVELS = {
    "native",
    "via_software",
    "third_party"
}

VALID_OUTPUT_TYPES = {
    "raw",
    "processed",
    "derived"
}

VALID_VERIFICATION_STATUSES = {
    "unverified",
    "manufacturer_documented",
    "independently_verified"
}


def create_or_get_manufacturer(manufacturer_name):
    if not manufacturer_name:
        return None

    manufacturer_name = manufacturer_name.strip()
    manufacturer_row = Manufacturers.objects.filter(name=manufacturer_name).first()

    if manufacturer_row:
        return manufacturer_row
    else:
        manufacturer_id = uuid.uuid4()
        manufacturer_row = Manufacturers(id=manufacturer_id, name=manufacturer_name)
        manufacturer_row.save()
        return manufacturer_row


def save_devices(devices):
    for device in devices:
        manufacturer = create_or_get_manufacturer(device["manufacturer"])
        device_name = device.get("model_name")

        # skip device if no name included
        if not device_name:
            continue

        # check for device record by manufacturer id and device name if manufacturer exists
        if manufacturer:
            device_row = DeviceModels.objects.filter(model_name=device_name.strip(), manufacturer_id=manufacturer.id).first()
        else: # else search for device name
            device_row = DeviceModels.objects.filter(model_name=device_name.strip()).first()

        # if device record already exists, update certain fields
        if device_row:
            if device.get("description"):
                device_row.description = device["description"]

            if device.get("regulatory_status"):
                device_row.regulatory_status = device["regulatory_status"]

            if device.get("model_number"):
                device_row.model_number = device["model_number"]
        else:
            device_row = DeviceModels(
                id=uuid.uuid4(),
                manufacturer_id=manufacturer.id if manufacturer else None,
                model_name=device_name,
                model_number=device.get("model_number"),
                description=device.get("description"),
                regulatory_status=device.get("regulatory_status")
            )

        device_row.save()



def save_software(software_list):
    for software in software_list:
        manufacturer = create_or_get_manufacturer(software["manufacturer"])
        software_name = software.get("software_name")

        # skip software entry if no name included
        if not software_name:
            continue

        # check for software record by manufacturer id and device name if manufacturer exists
        if manufacturer:
            software_row = SoftwareProducts.objects.filter(software_name=software_name, manufacturer_id=manufacturer.id).first()
        else: # else search for software name
            software_row = SoftwareProducts.objects.filter(software_name=software_name).first()

        # technical specs is a JSON field for integrations and pricing details
        technical_specs = {}

        if software.get("integrations"):
            technical_specs["integrations"] = software["integrations"]

        if software.get("pricing_model"):
            technical_specs["pricing_model"] = software["pricing_model"]

        if software.get("pricing_details"):
            technical_specs["pricing_details"] = software["pricing_details"]

        # if software record already exists, update certain fields
        if software_row:
            if software.get("software_type"):
                software_row.software_type = software["software_type"]

            if software.get("description"):
                software_row.description = software["description"]

            if software.get("website_url"):
                software_row.website_url = software["website_url"]

            if software.get("product_url"):
                software_row.product_url = software["product_url"]

            # update technical specs with newly discovered details
            existing_specs = software_row.technical_specifications or {}
            existing_specs.update(technical_specs)
            software_row.technical_specifications = existing_specs
        else:
            software_row = SoftwareProducts(
                id=uuid.uuid4(),
                manufacturer_id=manufacturer.id if manufacturer else None,
                software_name=software_name,
                software_type=software.get("software_type"),
                description=software.get("description"),
                website_url=software.get("website_url"),
                product_url=software.get("product_url"),
                technical_specifications=technical_specs
            )

        software_row.save()


def save_measurements(measurements):
    for measurement in measurements:
        measurement_name = measurement.get("measurement_name")
        measurement_data_type = measurement.get("data_type")

        if isinstance(measurement_data_type, str):
            measurement_data_type = measurement_data_type.strip().lower()

        if not measurement_name or measurement_data_type not in VALID_MEASUREMENT_DATA_TYPES:
            continue

        measurement_name = measurement_name.strip()
        measurement_slug = slugify(measurement_name)

        if not measurement_slug:
            continue

        measurement_row = Measurements.objects.filter(slug=measurement_slug).first()

        if measurement_row:
            if measurement.get("description"):
                measurement_row.description = measurement["description"]
            if measurement.get("data_type"):
                measurement_row.data_type = measurement_data_type
            if measurement.get("canonical_unit"):
                measurement_row.canonical_unit = measurement["canonical_unit"]
        else:
            measurement_row = Measurements(
                id=uuid.uuid4(),
                name=measurement_name,
                slug=measurement_slug,
                description=measurement.get("description"),
                data_type=measurement_data_type,
                canonical_unit=measurement.get("canonical_unit")
            )

        measurement_row.save()


def normalize_measurement_name(name):
    name = name.lower().strip()
    name = re.sub(r"\([^)]*\)", "", name)
    name = re.sub(r"[^a-z0-9\s]", " ", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip()


def find_measurement(measurement_name):
    normalized_measurement_name = normalize_measurement_name(measurement_name)

    measurements = Measurements.objects.all()

    # first: exact normalized match
    for measurement in measurements:
        db_name = normalize_measurement_name(measurement.name)

        if normalized_measurement_name == db_name:
            return measurement

    # second: similarity matching - if no db record found
    best_match = None
    best_score = 0

    for measurement in measurements:
        db_name = normalize_measurement_name(measurement.name)

        score = SequenceMatcher(
            None,
            normalized_measurement_name,
            db_name
        ).ratio()

        if score > best_score:
            best_score = score
            best_match = measurement

    # Only accept very high similarity
    if best_score >= 0.90:
        return best_match

    return None


def save_device_measurements(device_name, measurements_supported):
    if not device_name:
        return

    device_row = DeviceModels.objects.filter(model_name=device_name.strip()).first()

    if not device_row:
        return

    for measurement in measurements_supported:
        measurement_name = measurement.get("measurement_name")

        if not measurement_name:
            continue

        capability_level = measurement.get("capability_level")
        output_type = measurement.get("output_type")
        verification_status = measurement.get("verification_status")

        if isinstance(capability_level, str):
            capability_level = capability_level.strip().lower()
        if capability_level not in VALID_CAPABILITY_LEVELS:
            print(f"Invalid capability level: {capability_level}")
            continue

        if isinstance(output_type, str):
            output_type = output_type.strip().lower()
        if output_type not in VALID_OUTPUT_TYPES:
            print(f"Invalid output type: {output_type}")
            continue

        if isinstance(verification_status, str):
            verification_status = verification_status.strip().lower()
        if not verification_status or verification_status not in VALID_VERIFICATION_STATUSES:
            print(f"Invalid verification status: {verification_status}")
            verification_status = "unverified"

        extracted_measurement_row = find_measurement(measurement_name)
        if not extracted_measurement_row:
            continue

        device_measurement = DeviceMeasurements.objects.filter(device_model=device_row,measurement=extracted_measurement_row).first()

        if device_measurement:
            device_measurement.capability_level = capability_level
            device_measurement.output_type = output_type
            device_measurement.verification_status = verification_status
            if measurement.get("notes"):
                device_measurement.notes = measurement["notes"]
        else:
            device_measurement = DeviceMeasurements(
                id=uuid.uuid4(),
                device_model=device_row,
                measurement=extracted_measurement_row,
                capability_level=capability_level,
                output_type=output_type,
                verification_status=verification_status,
                notes=measurement.get("notes")
            )

        device_measurement.save()


def save_software_measurements(software_name, measurements_supported):
    if not software_name:
        return

    software_row = SoftwareProducts.objects.filter(software_name=software_name.strip()).first()

    if not software_row:
        return

    for measurement in measurements_supported:
        measurement_name = measurement.get("measurement_name")

        if not measurement_name:
            continue

        capability_level = measurement.get("capability_level")
        output_type = measurement.get("output_type")
        verification_status = measurement.get("verification_status")

        if isinstance(capability_level, str):
            capability_level = capability_level.strip().lower()
        if capability_level not in VALID_CAPABILITY_LEVELS:
            print(f"Invalid capability level: {capability_level}")
            continue

        if isinstance(output_type, str):
            output_type = output_type.strip().lower()
        if output_type not in VALID_OUTPUT_TYPES:
            print(f"Invalid output type: {output_type}")
            continue

        if isinstance(verification_status, str):
            verification_status = verification_status.strip().lower()
        if not verification_status or verification_status not in VALID_VERIFICATION_STATUSES:
            print(f"Invalid verification status: {verification_status}")
            verification_status = "unverified"

        extracted_measurement_row = find_measurement(measurement_name)
        if not extracted_measurement_row:
            continue

        software_measurement = SoftwareMeasurements.objects.filter(software_product=software_row,measurement=extracted_measurement_row).first()

        if software_measurement:
            software_measurement.capability_level = capability_level
            software_measurement.output_type = output_type
            software_measurement.verification_status = verification_status
            if measurement.get("notes"):
                software_measurement.notes = measurement["notes"]
        else:
            software_measurement = SoftwareMeasurements(
                id=uuid.uuid4(),
                software_product=software_row,
                measurement=extracted_measurement_row,
                capability_level=capability_level,
                output_type=output_type,
                verification_status=verification_status,
                notes=measurement.get("notes")
            )

        software_measurement.save()
