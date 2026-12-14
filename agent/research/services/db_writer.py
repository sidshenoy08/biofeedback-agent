import uuid

from django.utils.text import slugify

from ..models import Manufacturers, DeviceModels, SoftwareProducts, Measurements


VALID_MEASUREMENT_DATA_TYPES = [
    "numeric",
    "categorical",
    "waveform",
    "event",
    "derived"
]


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
            device_row = DeviceModels.objects.filter(model_name=device_name, manufacturer_id=manufacturer.id).first()
        else: # else search for device name
            device_row = DeviceModels.objects.filter(model_name=device_name).first()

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
