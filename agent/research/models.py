# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class DeviceDataInterfaces(models.Model):
    id = models.UUIDField(primary_key=True)
    device_model = models.ForeignKey('DeviceModels', models.DB_CASCADE)
    interface_type = models.CharField(max_length=50)
    available = models.BooleanField(blank=True, null=True)
    export_format = models.CharField(max_length=100, blank=True, null=True)
    access_type = models.CharField(max_length=50, blank=True, null=True)
    documentation_url = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'device_data_interfaces'


class DeviceEvidence(models.Model):
    id = models.UUIDField(primary_key=True)
    source = models.ForeignKey('ResearchSources', models.DO_NOTHING)
    manufacturer = models.ForeignKey('Manufacturers', models.DO_NOTHING, blank=True, null=True)
    device_model = models.ForeignKey('DeviceModels', models.DO_NOTHING, blank=True, null=True)
    device_measurement = models.ForeignKey('DeviceMeasurements', models.DO_NOTHING, blank=True, null=True)
    sensor = models.ForeignKey('DeviceSensors', models.DO_NOTHING, blank=True, null=True)
    data_interface = models.ForeignKey(DeviceDataInterfaces, models.DO_NOTHING, blank=True, null=True)
    test = models.ForeignKey('Tests', models.DO_NOTHING, blank=True, null=True)
    measurement = models.ForeignKey('Measurements', models.DO_NOTHING, blank=True, null=True)
    claim_title = models.CharField(max_length=500)
    claim_description = models.TextField()
    evidence_excerpt = models.TextField(blank=True, null=True)
    page_number = models.CharField(max_length=50, blank=True, null=True)
    section_reference = models.TextField(blank=True, null=True)
    evidence_direction = models.CharField(max_length=20)
    evidence_strength = models.CharField(max_length=20, blank=True, null=True)
    verification_status = models.CharField(max_length=30, blank=True, null=True)
    reviewer_notes = models.TextField(blank=True, null=True)
    reviewed_by = models.CharField(max_length=255, blank=True, null=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'device_evidence'


class DeviceMeasurements(models.Model):
    id = models.UUIDField(primary_key=True)
    device_model = models.ForeignKey('DeviceModels', models.DB_CASCADE)
    measurement = models.ForeignKey('Measurements', models.DO_NOTHING)
    capability_level = models.CharField(max_length=30)
    output_type = models.CharField(max_length=30)
    measurement_notes = models.TextField(blank=True, null=True)
    verification_status = models.CharField(max_length=30, blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'device_measurements'
        unique_together = (('device_model', 'measurement'),)


class DeviceModelCategories(models.Model):
    id = models.UUIDField(primary_key=True)
    device_model = models.ForeignKey('DeviceModels', models.DB_CASCADE)
    category = models.ForeignKey('TestCategories', models.DO_NOTHING)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'device_model_categories'
        unique_together = (('device_model', 'category'),)


class DeviceModelSensors(models.Model):
    id = models.UUIDField(primary_key=True)
    device_model = models.ForeignKey('DeviceModels', models.DB_CASCADE)
    sensor = models.ForeignKey('DeviceSensors', models.DO_NOTHING)
    inclusion_type = models.CharField(max_length=30, blank=True, null=True)
    quantity = models.IntegerField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'device_model_sensors'
        unique_together = (('device_model', 'sensor'),)


class DeviceModels(models.Model):
    id = models.UUIDField(primary_key=True)
    manufacturer = models.ForeignKey('Manufacturers', models.DO_NOTHING)
    model_name = models.CharField(max_length=255)
    model_number = models.CharField(max_length=150, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    intended_use = models.TextField(blank=True, null=True)
    regulatory_status = models.CharField(max_length=50, blank=True, null=True)
    regulatory_details = models.TextField(blank=True, null=True)
    product_url = models.TextField(blank=True, null=True)
    is_discontinued = models.BooleanField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'device_models'
        unique_together = (('manufacturer', 'model_number'),)


class DeviceOffers(models.Model):
    id = models.UUIDField(primary_key=True)
    device_model = models.ForeignKey(DeviceModels, models.DO_NOTHING)
    vendor = models.ForeignKey('Vendors', models.DO_NOTHING)
    offer_title = models.CharField(max_length=500, blank=True, null=True)
    vendor_sku = models.CharField(max_length=150, blank=True, null=True)
    listing_url = models.TextField()
    condition = models.CharField(max_length=30)
    availability_status = models.CharField(max_length=30, blank=True, null=True)
    currency = models.CharField(max_length=3)
    device_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    shipping_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    setup_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    other_one_time_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    software_monthly_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    software_annual_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    subscription_required = models.BooleanField(blank=True, null=True)
    warranty_months = models.IntegerField(blank=True, null=True)
    calibration_included = models.BooleanField(blank=True, null=True)
    calibration_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    seller_verified = models.BooleanField(blank=True, null=True)
    price_verified = models.BooleanField(blank=True, null=True)
    last_verified_at = models.DateTimeField(blank=True, null=True)
    offer_notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'device_offers'


class DeviceSensors(models.Model):
    id = models.UUIDField(primary_key=True)
    manufacturer = models.ForeignKey('Manufacturers', models.DO_NOTHING, blank=True, null=True)
    sensor_name = models.CharField(max_length=255)
    sensor_type = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    specifications = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'device_sensors'


class Manufacturers(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(unique=True, max_length=255)
    website = models.TextField(blank=True, null=True)
    headquarters_country = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'manufacturers'


class Measurements(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=200)
    slug = models.CharField(unique=True, max_length=200)
    description = models.TextField(blank=True, null=True)
    data_type = models.CharField(max_length=30)
    canonical_unit = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'measurements'


class OfferComponents(models.Model):
    id = models.UUIDField(primary_key=True)
    offer = models.ForeignKey(DeviceOffers, models.DB_CASCADE)
    component_name = models.CharField(max_length=255)
    component_type = models.CharField(max_length=40)
    inclusion_status = models.CharField(max_length=30)
    quantity = models.IntegerField(blank=True, null=True)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    recurring = models.BooleanField(blank=True, null=True)
    recurrence_period = models.CharField(max_length=20, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'offer_components'


class OfferPriceHistory(models.Model):
    id = models.UUIDField(primary_key=True)
    offer = models.ForeignKey(DeviceOffers, models.DB_CASCADE)
    captured_at = models.DateTimeField(blank=True, null=True)
    currency = models.CharField(max_length=3)
    device_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    shipping_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    setup_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    other_one_time_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    software_monthly_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    software_annual_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    availability_status = models.CharField(max_length=30, blank=True, null=True)
    source_url = models.TextField(blank=True, null=True)
    verification_status = models.CharField(max_length=30, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'offer_price_history'


class ResearchSources(models.Model):
    id = models.UUIDField(primary_key=True)
    title = models.TextField()
    source_type = models.CharField(max_length=50)
    publisher = models.CharField(max_length=255, blank=True, null=True)
    author = models.TextField(blank=True, null=True)
    source_url = models.TextField(blank=True, null=True)
    doi = models.CharField(max_length=255, blank=True, null=True)
    publication_date = models.DateField(blank=True, null=True)
    access_date = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    source_identifier = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'research_sources'


class SoftwareEvidence(models.Model):
    id = models.UUIDField(primary_key=True)
    software_product = models.ForeignKey('SoftwareProducts', models.DB_CASCADE)
    source = models.ForeignKey(ResearchSources, models.DO_NOTHING, blank=True, null=True)
    claim_title = models.CharField(max_length=255, blank=True, null=True)
    claim_description = models.TextField(blank=True, null=True)
    evidence_excerpt = models.TextField(blank=True, null=True)
    verification_status = models.CharField(max_length=100, blank=True, null=True)
    evidence_strength = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'software_evidence'


class SoftwareIntegrations(models.Model):
    id = models.UUIDField(primary_key=True)
    software_product = models.ForeignKey('SoftwareProducts', models.DB_CASCADE)
    integration_type = models.CharField(max_length=100)
    integration_name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    available = models.BooleanField(blank=True, null=True)
    documentation_url = models.TextField(blank=True, null=True)
    supported_formats = models.JSONField(blank=True, null=True)
    verification_status = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'software_integrations'


class SoftwareMeasurements(models.Model):
    id = models.UUIDField(primary_key=True)
    software_product = models.ForeignKey('SoftwareProducts', models.DB_CASCADE)
    measurement = models.ForeignKey(Measurements, models.DO_NOTHING)
    capability_level = models.CharField(max_length=50, blank=True, null=True)
    output_type = models.CharField(max_length=50, blank=True, null=True)
    verification_status = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'software_measurements'
        unique_together = (('software_product', 'measurement'),)


class SoftwareProducts(models.Model):
    id = models.UUIDField(primary_key=True)
    manufacturer = models.ForeignKey(Manufacturers, models.DO_NOTHING, blank=True, null=True)
    software_name = models.CharField(max_length=255)
    software_type = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    website_url = models.TextField(blank=True, null=True)
    product_url = models.TextField(blank=True, null=True)
    supported_platforms = models.JSONField(blank=True, null=True)
    technical_specifications = models.JSONField(blank=True, null=True)
    pricing_model = models.CharField(max_length=100, blank=True, null=True)
    pricing_details = models.TextField(blank=True, null=True)
    regulatory_status = models.CharField(max_length=100, blank=True, null=True)
    verification_status = models.CharField(max_length=100, blank=True, null=True)
    last_verified_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'software_products'


class TestCategories(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=150)
    slug = models.CharField(unique=True, max_length=150)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'test_categories'


class TestMeasurements(models.Model):
    id = models.UUIDField(primary_key=True)
    test = models.ForeignKey('Tests', models.DB_CASCADE)
    measurement = models.ForeignKey(Measurements, models.DO_NOTHING)
    requirement_level = models.CharField(max_length=20)
    measurement_role = models.CharField(max_length=20)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'test_measurements'
        unique_together = (('test', 'measurement'), ('id', 'test'),)


class TestRequirements(models.Model):
    id = models.UUIDField(primary_key=True)
    test = models.ForeignKey('Tests', models.DB_CASCADE)
    test_measurement = models.ForeignKey(TestMeasurements, models.DO_NOTHING, blank=True, null=True)
    parameter_key = models.CharField(max_length=150)
    parameter_label = models.CharField(max_length=200)
    value_type = models.CharField(max_length=20)
    operator = models.CharField(max_length=20)
    numeric_value = models.DecimalField(blank=True, null=True)
    min_numeric_value = models.DecimalField(blank=True, null=True)
    max_numeric_value = models.DecimalField(blank=True, null=True)
    text_value = models.TextField(blank=True, null=True)
    boolean_value = models.BooleanField(blank=True, null=True)
    unit = models.CharField(max_length=50, blank=True, null=True)
    importance = models.CharField(max_length=20)
    rationale = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'test_requirements'


class Tests(models.Model):
    id = models.UUIDField(primary_key=True)
    category = models.ForeignKey(TestCategories, models.DO_NOTHING)
    name = models.CharField(max_length=200)
    slug = models.CharField(unique=True, max_length=200)
    description = models.TextField(blank=True, null=True)
    clinical_purpose = models.TextField(blank=True, null=True)
    testing_method = models.TextField(blank=True, null=True)
    intended_use = models.TextField(blank=True, null=True)
    evidence_status = models.CharField(max_length=30)
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'tests'


class Vendors(models.Model):
    id = models.UUIDField(primary_key=True)
    vendor_name = models.CharField(max_length=255)
    website = models.TextField(blank=True, null=True)
    vendor_type = models.CharField(max_length=40)
    country = models.CharField(max_length=100, blank=True, null=True)
    contact_email = models.TextField(blank=True, null=True)
    contact_phone = models.CharField(max_length=100, blank=True, null=True)
    legitimacy_status = models.CharField(max_length=30, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vendors'
        unique_together = (('vendor_name', 'website'),)
