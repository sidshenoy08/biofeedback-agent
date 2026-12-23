import uuid
from difflib import SequenceMatcher
from url_normalize import url_normalize

from django.utils import timezone
from django.utils.text import slugify

from ..models import *
from .db_constants import *
from .helpers import *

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


def save_devices(device):
    manufacturer = create_or_get_manufacturer(device["manufacturer"])
    device_name = device.get("model_name")

    # skip device if no name included
    if not device_name:
        return None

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
    return device_row


def save_software(software):
    manufacturer = create_or_get_manufacturer(software["manufacturer"])
    software_name = software.get("software_name")

    # skip software entry if no name included
    if not software_name:
        return None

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
    return software_row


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


def create_research_run(topic, search_queries=None):
    research_run = ResearchRuns(
        id=uuid.uuid4(),
        topic=topic,
        status="running",
        started_at=timezone.now(),
        search_queries=search_queries or [],
        sources_found=0,
        entities_extracted=0
    )

    research_run.save()
    return research_run


def save_research_run_sources(research_run, sources):
    for source in sources:
        ResearchRunSources.objects.get_or_create(
            research_run=research_run,
            source=source
        )


def complete_research_run(research_run, status, sources_found, entities_extracted, error_message=None):
    research_run.status = status
    research_run.completed_at = timezone.now()
    research_run.sources_found = sources_found
    research_run.entities_extracted = entities_extracted
    research_run.error_message = error_message

    research_run.save()
    return research_run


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


def save_device_measurements(device_row, measurements_supported):
    saved_device_measurements = []

    if not device_row or not measurements_supported:
        return []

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
        saved_device_measurements.append({
            "extracted_measurement": measurement,
            "device_measurement": device_measurement
        })

    return saved_device_measurements


def save_software_measurements(software_row, measurements_supported):
    saved_software_measurements = []

    if not software_row or not measurements_supported:
        return []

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
        saved_software_measurements.append({
            "extracted_measurement": measurement,
            "software_measurement": software_measurement
        })

    return saved_software_measurements


def save_sources(sources):
    saved_sources = []

    for source in sources:
        source_title = source.get("title")
        source_url = source.get("source_url")

        # skip source if no source title or url provided
        if not source_title or not source_url:
            continue

        canonical_url = url_normalize(source_url)
        source_doi = source.get("doi")
        if isinstance(source_doi, str):
            source_doi = source_doi.strip()

        # check if source record already exists by looking up doi (if available) or canonical url as backup
        if source_doi:
            source_row = ResearchSources.objects.filter(doi=source_doi).first()
        else:
            source_row = ResearchSources.objects.filter(canonical_url=canonical_url).first()

        publication_date = parse_date(source.get("publication_date"))

        # check if source type is valid based on schema definition
        source_type = source.get("source_type")
        if isinstance(source_type, str):
            source_type = source_type.strip().lower()
        if not source_type or source_type not in VALID_SOURCE_TYPES:
            print(f"Invalid source type: {source_type}")
            source_type = "other"

        # if source record already exists, update certain fields
        if source_row:
            source_row.source_type = source_type

            if source.get("publisher"):
                source_row.publisher = source["publisher"]

            if source.get("author"):
                source_row.author = source["author"]

            if source.get("doi"):
                source_row.doi = source["doi"]

            if publication_date:
                source_row.publication_date = publication_date

            if source.get("description"):
                source_row.description = source["description"]
        else:
            source_row = ResearchSources(
                id=uuid.uuid4(),
                title=source_title,
                source_type=source_type,
                publisher=source.get("publisher"),
                author=source.get("author"),
                source_url=source_url,
                canonical_url=canonical_url,
                doi=source.get("doi"),
                publication_date=publication_date if publication_date else None,
                description=source.get("description")
            )

        source_row.save()
        saved_sources.append(source_row)

    return saved_sources


def save_device_evidence(device_row, device_evidence, research_run):
    saved_evidence = []

    if not device_row or not device_evidence or not research_run:
        return saved_evidence

    for evidence in device_evidence:
        source_url = evidence.get("source_url")

        if not source_url:
            continue

        canonical_url = url_normalize(source_url)

        claim_title = evidence.get("claim_title")
        claim_description = evidence.get("claim_description")

        if not claim_title or not claim_description:
            continue

        source_row = ResearchSources.objects.filter(
            canonical_url=canonical_url
        ).first()

        if not source_row:
            print(f"Evidence source not found: {source_url}")
            source_row = ResearchSources(
                id=uuid.uuid4(),
                title=evidence.get("claim_title"),
                source_type="other",
                source_url=source_url,
                canonical_url=canonical_url,
                description=evidence.get("claim_description")
            )
            source_row.save()
            save_research_run_sources(research_run, [source_row])

        evidence_direction = evidence.get("evidence_direction")

        if isinstance(evidence_direction, str):
            evidence_direction = evidence_direction.strip().lower()

        if evidence_direction not in VALID_EVIDENCE_DIRECTIONS:
            print(f"Invalid evidence direction: {evidence_direction}")
            evidence_direction = "neutral"

        evidence_row = DeviceEvidence(
            id=uuid.uuid4(),
            source=source_row,
            research_run=research_run,
            device_model=device_row,
            claim_title=claim_title,
            claim_description=claim_description,
            evidence_excerpt=evidence.get("evidence_excerpt"),
            evidence_direction=evidence_direction,
            verification_status="unreviewed"
        )

        evidence_row.save()
        saved_evidence.append(evidence_row)

    return saved_evidence


def save_device_measurement_evidence(device_measurement_row, measurement_evidence, research_run):
    saved_evidence = []

    if not device_measurement_row or not measurement_evidence or not research_run:
        return saved_evidence

    for evidence in measurement_evidence:
        source_url = evidence.get("source_url")

        if not source_url:
            continue

        canonical_url = url_normalize(source_url)

        claim_title = evidence.get("claim_title")
        claim_description = evidence.get("claim_description")

        if not claim_title or not claim_description:
            continue

        source_row = ResearchSources.objects.filter(
            canonical_url=canonical_url
        ).first()

        if not source_row:
            print(f"Evidence source not found: {source_url}")
            source_row = ResearchSources(
                id=uuid.uuid4(),
                title=evidence.get("claim_title"),
                source_type="other",
                source_url=source_url,
                canonical_url=canonical_url,
                description=evidence.get("claim_description")
            )
            source_row.save()
            save_research_run_sources(research_run, [source_row])

        evidence_direction = evidence.get("evidence_direction")

        if isinstance(evidence_direction, str):
            evidence_direction = evidence_direction.strip().lower()

        if evidence_direction not in VALID_EVIDENCE_DIRECTIONS:
            print(f"Invalid evidence direction: {evidence_direction}")
            evidence_direction = "neutral"

        evidence_row = DeviceEvidence(
            id=uuid.uuid4(),
            source=source_row,
            research_run=research_run,
            device_measurement=device_measurement_row,
            claim_title=claim_title,
            claim_description=claim_description,
            evidence_excerpt=evidence.get("evidence_excerpt"),
            evidence_direction=evidence_direction,
            verification_status="unreviewed"
        )

        evidence_row.save()
        saved_evidence.append(evidence_row)

    return saved_evidence


def save_software_evidence(software_row, software_evidence, research_run):
    saved_evidence = []

    if not software_row or not software_evidence or not research_run:
        return saved_evidence

    for evidence in software_evidence:
        source_url = evidence.get("source_url")

        if not source_url:
            continue

        canonical_url = url_normalize(source_url)

        claim_title = evidence.get("claim_title")
        claim_description = evidence.get("claim_description")

        if not claim_title or not claim_description:
            continue

        source_row = ResearchSources.objects.filter(
            canonical_url=canonical_url
        ).first()

        if not source_row:
            print(f"Evidence source not found: {source_url}")
            source_row = ResearchSources(
                id=uuid.uuid4(),
                title=evidence.get("claim_title"),
                source_type="other",
                source_url=source_url,
                canonical_url=canonical_url,
                description=evidence.get("claim_description")
            )
            source_row.save()
            save_research_run_sources(research_run, [source_row])

        evidence_direction = evidence.get("evidence_direction")

        if isinstance(evidence_direction, str):
            evidence_direction = evidence_direction.strip().lower()

        if evidence_direction not in VALID_EVIDENCE_DIRECTIONS:
            print(f"Invalid evidence direction: {evidence_direction}")
            evidence_direction = "neutral"

        evidence_row = SoftwareEvidence(
            id=uuid.uuid4(),
            source=source_row,
            research_run=research_run,
            software_product=software_row,
            claim_title=claim_title,
            claim_description=claim_description,
            evidence_excerpt=evidence.get("evidence_excerpt"),
            evidence_direction=evidence_direction,
            verification_status="unreviewed"
        )

        evidence_row.save()
        saved_evidence.append(evidence_row)

    return saved_evidence


def save_software_measurement_evidence(software_row, measurement_evidence, research_run):
    saved_evidence = []

    if not software_row or not measurement_evidence or not research_run:
        return saved_evidence

    for evidence in measurement_evidence:
        source_url = evidence.get("source_url")

        if not source_url:
            continue

        canonical_url = url_normalize(source_url)

        claim_title = evidence.get("claim_title")
        claim_description = evidence.get("claim_description")

        if not claim_title or not claim_description:
            continue

        source_row = ResearchSources.objects.filter(
            canonical_url=canonical_url
        ).first()

        if not source_row:
            print(f"Evidence source not found: {source_url}")
            source_row = ResearchSources(
                id=uuid.uuid4(),
                title=evidence.get("claim_title"),
                source_type="other",
                source_url=source_url,
                canonical_url=canonical_url,
                description=evidence.get("claim_description")
            )
            source_row.save()
            save_research_run_sources(research_run, [source_row])

        evidence_direction = evidence.get("evidence_direction")

        if isinstance(evidence_direction, str):
            evidence_direction = evidence_direction.strip().lower()

        if evidence_direction not in VALID_EVIDENCE_DIRECTIONS:
            print(f"Invalid evidence direction: {evidence_direction}")
            evidence_direction = "neutral"

        evidence_row = SoftwareEvidence(
            id=uuid.uuid4(),
            software_product=software_row,
            source=source_row,
            research_run=research_run,
            claim_title=claim_title,
            claim_description=claim_description,
            evidence_excerpt=evidence.get("evidence_excerpt"),
            evidence_direction=evidence_direction,
            verification_status="unreviewed"
        )

        evidence_row.save()
        saved_evidence.append(evidence_row)

    return saved_evidence
