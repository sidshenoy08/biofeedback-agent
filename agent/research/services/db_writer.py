import uuid

from ..models import Manufacturers, DeviceModels


def create_or_get_manufacturer(manufacturer_name):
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

        device_name = device.get("name")

        if not device_name:
            continue

        device_row = DeviceModels.objects.filter(model_name=device_name, manufacturer_id=manufacturer.id).first()

        if device_row:
            if device.get("description"):
                device_row.description = device["description"]

            if device.get("regulatory_status"):
                device_row.regulatory_status = device["regulatory_status"]

            if device.get("model_number"):
                device_row.model_number = device["model_number"]
        else:
            device_id = uuid.uuid4()
            device_row = DeviceModels(
                id=uuid.uuid4(),
                manufacturer_id=manufacturer.id,
                model_name=device_name,
                model_number=device.get("model_number"),
                description=device.get("description"),
                regulatory_status=device.get("regulatory_status")
            )

        device_row.save()
