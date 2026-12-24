# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models
from django.contrib.postgres.functions import RandomUUID
from django.db.models.functions import Now
from django.db.models import F, Q


class Manufacturers(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    name = models.CharField(unique=True, max_length=255)
    website = models.TextField(blank=True, null=True)
    headquarters_country = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(db_default=Now())
    updated_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'manufacturers'


class Measurements(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    name = models.CharField(max_length=200)
    slug = models.CharField(unique=True, max_length=200)
    description = models.TextField(blank=True, null=True)
    data_type = models.CharField(max_length=30)
    canonical_unit = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'measurements'


class DeviceModels(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    manufacturer = models.ForeignKey('Manufacturers', models.DO_NOTHING)
    model_name = models.CharField(max_length=255)
    model_number = models.CharField(max_length=150, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    intended_use = models.TextField(blank=True, null=True)
    regulatory_status = models.CharField(max_length=50, default='unknown')
    regulatory_details = models.TextField(blank=True, null=True)
    product_url = models.TextField(blank=True, null=True)
    is_discontinued = models.BooleanField(default=False)
    created_at = models.DateTimeField(db_default=Now())
    updated_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'device_models'
        unique_together = (('manufacturer', 'model_number'),)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(regulatory_status__in=['unknown', 'research_only', 'wellness', 'medical_device', 'other']),
                name="regulatory_status_valid",
            )
        ]


class DeviceMeasurements(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    device_model = models.ForeignKey('DeviceModels', models.DB_CASCADE)
    measurement = models.ForeignKey('Measurements', models.DO_NOTHING)
    capability_level = models.CharField(max_length=30)
    output_type = models.CharField(max_length=30)
    notes = models.TextField(blank=True, null=True)
    verification_status = models.CharField(max_length=30, default='unverified')
    created_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'device_measurements'
        unique_together = (('device_model', 'measurement'),)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capability_level__in=['native', 'via_software', 'third_party']),
                name="device_measurements_capability_level_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(output_type__in=['raw', 'processed', 'derived']),
                name="device_measurements_output_type_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(verification_status__in=['unverified', 'manufacturer_documented', 'independently_verified']),
                name="device_measurements_verification_status_valid",
            )
        ]


class SoftwareProducts(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    manufacturer = models.ForeignKey(Manufacturers, models.DO_NOTHING, blank=True, null=True)
    software_name = models.CharField(max_length=255)
    software_type = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    website_url = models.TextField(blank=True, null=True)
    product_url = models.TextField(blank=True, null=True)
    supported_platforms = models.JSONField(default=list)
    technical_specifications = models.JSONField(default=dict)
    created_at = models.DateTimeField(db_default=Now())
    updated_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'software_products'


class SoftwareMeasurements(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    software_product = models.ForeignKey('SoftwareProducts', models.DB_CASCADE)
    measurement = models.ForeignKey(Measurements, models.DO_NOTHING)
    capability_level = models.CharField(max_length=30)
    output_type = models.CharField(max_length=30)
    verification_status = models.CharField(max_length=30, default='unverified')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'software_measurements'
        unique_together = (('software_product', 'measurement'),)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capability_level__in=['native', 'via_software', 'third_party']),
                name="software_measurements_capability_level_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(output_type__in=['raw', 'processed', 'derived']),
                name="software_measurements_output_type_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    verification_status__in=['unverified', 'manufacturer_documented', 'independently_verified']),
                name="software_measurements_verification_status_valid",
            )
        ]


class ResearchRuns(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    topic = models.TextField()
    status = models.CharField(max_length=30, default='pending')
    started_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    search_queries = models.JSONField(default=list)
    sources_found = models.IntegerField(default=0)
    entities_extracted = models.IntegerField(default=0)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'research_runs'
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=['pending', 'running', 'completed', 'partially_completed', 'failed']),
                name="research_runs_status_valid",
            ),
            models.CheckConstraint(
                condition=(
                        Q(completed_at__isnull=True)
                        | Q(started_at__isnull=True)
                        | Q(completed_at__gte=F("started_at"))
                ),
                name="runs_completed_after_or_equal_started",
            ),
            models.CheckConstraint(
                condition=(Q(sources_found__gte=0)),
                name="runs_sources_found_valid",
            ),
            models.CheckConstraint(
                condition=(Q(entities_extracted__gte=0)),
                name="runs_entities_extracted_valid",
            )
        ]


class ResearchSources(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    title = models.TextField()
    source_type = models.CharField(max_length=50)
    publisher = models.CharField(max_length=255, blank=True, null=True)
    author = models.TextField(blank=True, null=True)
    source_url = models.TextField(blank=True, null=True)
    canonical_url = models.TextField(unique=True)
    doi = models.CharField(max_length=255, blank=True, null=True)
    publication_date = models.DateField(blank=True, null=True)
    access_date = models.DateField(db_default=Now())
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(db_default=Now())
    updated_at = models.DateTimeField(db_default=Now())
    journal = models.CharField(max_length=255, blank=True, null=True)
    evidence_type = models.CharField(max_length=100, blank=True, null=True)
    evidence_strength = models.CharField(max_length=100, blank=True, null=True)
    claims_supported = models.JSONField(default=list)

    class Meta:
        managed = False
        db_table = 'research_sources'
        constraints = [
            models.CheckConstraint(
                condition=Q(source_type__in=['manufacturer_manual',
            'manufacturer_website',
            'product_specification',
            'research_paper',
            'clinical_study',
            'regulatory_database',
            'independent_review',
            'vendor_listing',
            'other']),
                name="research_source_type_valid",
            )
        ]


class DeviceEvidence(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    source = models.ForeignKey('ResearchSources', models.DO_NOTHING)
    research_run = models.ForeignKey('ResearchRuns', models.DO_NOTHING)
    manufacturer = models.ForeignKey('Manufacturers', models.DO_NOTHING, blank=True, null=True)
    device_model = models.ForeignKey('DeviceModels', models.DO_NOTHING, blank=True, null=True)
    device_measurement = models.ForeignKey('DeviceMeasurements', models.DO_NOTHING, blank=True, null=True)
    claim_title = models.CharField(max_length=500)
    claim_description = models.TextField()
    evidence_excerpt = models.TextField(blank=True, null=True)
    evidence_direction = models.CharField(max_length=20, default='supports')
    verification_status = models.CharField(max_length=30, default='unreviewed')
    created_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'device_evidence'
        constraints = [
            models.CheckConstraint(
                condition=Q(evidence_direction__in=['supports', 'contradicts', 'neutral']),
                name="device_evidence_direction_valid",
            ),
            models.CheckConstraint(
                condition=Q(verification_status__in=['unreviewed', 'reviewed', 'accepted', 'rejected']),
                name="device_evidence_verification_status_valid",
            )
        ]


class SoftwareEvidence(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    software_product = models.ForeignKey('SoftwareProducts', models.DO_NOTHING)
    source = models.ForeignKey(ResearchSources, models.DO_NOTHING)
    research_run = models.ForeignKey(ResearchRuns, models.DO_NOTHING)
    claim_title = models.CharField(max_length=500)
    claim_description = models.TextField()
    evidence_excerpt = models.TextField(blank=True, null=True)
    evidence_direction = models.CharField(max_length=20, default='supports')
    verification_status = models.CharField(max_length=30, default='unreviewed')
    created_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'software_evidence'
        constraints = [
            models.CheckConstraint(
                condition=Q(evidence_direction__in=['supports', 'contradicts', 'neutral']),
                name="software_evidence_direction_valid",
            ),
            models.CheckConstraint(
                condition=Q(verification_status__in=['unreviewed', 'reviewed', 'accepted', 'rejected']),
                name="software_evidence_verification_status_valid",
            )
        ]


class ResearchRunSources(models.Model):
    id = models.UUIDField(primary_key=True, db_default=RandomUUID())
    research_run = models.ForeignKey('ResearchRuns', models.DB_CASCADE)
    source = models.ForeignKey('ResearchSources', models.DO_NOTHING)
    relevance_score = models.DecimalField(max_digits=6, decimal_places=5, blank=True, null=True)
    discovered_at = models.DateTimeField(db_default=Now())

    class Meta:
        managed = False
        db_table = 'research_run_sources'
        unique_together = (('research_run', 'source'),)
        constraints = [
            models.CheckConstraint(
                condition=(
                        Q(relevance_score__isnull=True)
                        | (Q(relevance_score__gte=0) & Q(relevance_score__lte=1))
                ),
                name="relevance_score_valid_range",
            )
        ]