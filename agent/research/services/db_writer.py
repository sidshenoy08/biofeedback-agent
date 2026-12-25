import uuid
from difflib import SequenceMatcher
from url_normalize import url_normalize

from django.utils import timezone
from django.utils.text import slugify

from ..models import *
from .db_constants import *
from .helpers import *

def create_or_get_manufacturer(manufacturer_name):
    if not isinstance(manufacturer_name, str) or not manufacturer_name.strip():
        return None

    manufacturer_name = " ".join(manufacturer_name.split())

    manufacturer_row = Manufacturers.objects.filter(
        name__iexact=manufacturer_name
    ).first()

    if manufacturer_row:
        return manufacturer_row

    manufacturer_row = Manufacturers(
        id=uuid.uuid4(),
        name=manufacturer_name
    )
    manufacturer_row.save()

    return manufacturer_row


def save_devices(device):
    manufacturer = create_or_get_manufacturer(device["manufacturer"])
    device_name = device.get("model_name")

    # skip device if no name included
    if not isinstance(device_name, str) or not device_name:
        return None

    device_name = " ".join(device_name.split())

    model_number = device.get("model_number")
    if isinstance(model_number, str):
        model_number = " ".join(model_number.split())
    else:
        model_number = None

    normalized_device_name = device_name.strip().lower()
    if model_number:
        normalized_model_number = model_number.strip().lower()
    else:
        normalized_model_number = None

    # check for device record by manufacturer id and device name if manufacturer exists
    if manufacturer:
        manufacturer_devices = list(
            DeviceModels.objects.filter(manufacturer_id=manufacturer.id)
        )

        device_row = find_unique_device_match(
            manufacturer_devices,
            "model_number",
            normalized_model_number
        )

        # Priority 2: manufacturer + model name
        if not device_row:
            device_row = find_unique_device_match(
                manufacturer_devices,
                "model_name",
                normalized_device_name
            )

        # If no match, look for an existing unbranded device
        if not device_row:
            unbranded_devices = list(
                DeviceModels.objects.filter(manufacturer__isnull=True)
            )

            # Priority 3: unbranded device + model number
            device_row = find_unique_device_match(
                unbranded_devices,
                "model_number",
                normalized_model_number
            )

            # Priority 4: unbranded device + model name
            if not device_row:
                device_row = find_unique_device_match(
                    unbranded_devices,
                    "model_name",
                    normalized_device_name
                )

            # Attach manufacturer to the matched unbranded device
            if device_row:
                device_row.manufacturer_id = manufacturer.id
    else:
        # search unbranded devices only if no manufacturer
        unbranded_devices = list(
            DeviceModels.objects.filter(manufacturer__isnull=True)
        )

        device_row = find_unique_device_match(
            unbranded_devices,
            "model_number",
            normalized_model_number
        )

        if not device_row:
            device_row = find_unique_device_match(
                unbranded_devices,
                "model_name",
                normalized_device_name
            )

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
            model_number=model_number,
            description=device.get("description"),
            regulatory_status=device.get("regulatory_status")
        )

    device_row.save()
    return device_row


def save_software(software):
    manufacturer = create_or_get_manufacturer(software["manufacturer"])
    software_name = software.get("software_name")

    # skip software entry if no name included
    if not isinstance(software_name, str) or not software_name.strip():
        return None

    software_name = " ".join(software_name.split())

    product_url = software.get("product_url")
    normalized_url = url_normalize(product_url) if product_url else None

    normalized_name = software_name.strip().lower()

    # check for software record by manufacturer id and device name if manufacturer exists
    if manufacturer:
        manufacturer_software = list(
            SoftwareProducts.objects.filter(manufacturer_id=manufacturer.id)
        )

        # Priority 1: Manufacturer + product URL
        software_row = find_unique_software_match(
            manufacturer_software,
            "product_url",
            normalized_url,
            url_field=True
        )

        # Priority 2: Manufacturer + software name
        if not software_row:
            software_row = find_unique_software_match(
                manufacturer_software,
                "software_name",
                normalized_name
            )

        # search existing unbranded software
        if not software_row:
            unbranded_software = list(
                SoftwareProducts.objects.filter(manufacturer__isnull=True)
            )

            # Priority 3: Unbranded software + product URL
            software_row = find_unique_software_match(
                unbranded_software,
                "product_url",
                normalized_url,
                url_field=True
            )

            # Priority 4: Unbranded software + software name
            if not software_row:
                software_row = find_unique_software_match(
                    unbranded_software,
                    "software_name",
                    normalized_name
                )

            # attach manufacturer to matched unbranded software
            if software_row:
                software_row.manufacturer_id = manufacturer.id
    else:
        # search for unbranded software if no manufacturer
        unbranded_software = list(
            SoftwareProducts.objects.filter(manufacturer__isnull=True)
        )

        software_row = find_unique_software_match(
            unbranded_software,
            "product_url",
            normalized_url,
            url_field=True
        )

        if not software_row:
            software_row = find_unique_software_match(
                unbranded_software,
                "software_name",
                normalized_name
            )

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
            product_url=product_url,
            technical_specifications=technical_specs
        )

    software_row.save()
    return software_row


def save_measurements(measurements):
    saved_measurements = []

    for measurement in measurements:
        measurement_name = measurement.get("measurement_name")
        measurement_data_type = measurement.get("data_type")

        if isinstance(measurement_data_type, str):
            measurement_data_type = measurement_data_type.strip().lower()

        if not measurement_name or measurement_data_type not in VALID_MEASUREMENT_DATA_TYPES:
            continue

        measurement_name = " ".join(measurement_name.split())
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
        saved_measurements.append(measurement_row)

    return saved_measurements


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

    if not normalized_measurement_name:
        return None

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


def save_entity_measurements(measurements_supported, device_row=None, software_row=None):
    saved_measurements = []

    # if both device and software are passed, this function is meant to run separately
    if bool(device_row) == bool(software_row):
        return []

    if (not device_row and not software_row) or not measurements_supported:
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

        measurement_row = None
        if device_row:
            measurement_row = DeviceMeasurements.objects.filter(device_model=device_row,measurement=extracted_measurement_row).first()
            if measurement_row:
                measurement_row.capability_level = capability_level
                measurement_row.output_type = output_type

                if VALID_VERIFICATION_STATUSES[verification_status] > VALID_VERIFICATION_STATUSES[measurement_row.verification_status]:
                    measurement_row.verification_status = verification_status
                if measurement.get("notes"):
                    measurement_row.notes = measurement["notes"]
            else:
                measurement_row = DeviceMeasurements(
                    id=uuid.uuid4(),
                    device_model=device_row,
                    measurement=extracted_measurement_row,
                    capability_level=capability_level,
                    output_type=output_type,
                    verification_status=verification_status,
                    notes=measurement.get("notes")
                )
        elif software_row:
            measurement_row = SoftwareMeasurements.objects.filter(software_product=software_row,                                                    measurement=extracted_measurement_row).first()
            if measurement_row:
                measurement_row.capability_level = capability_level
                measurement_row.output_type = output_type

                if VALID_VERIFICATION_STATUSES[verification_status] > VALID_VERIFICATION_STATUSES[measurement_row.verification_status]:
                    measurement_row.verification_status = verification_status
                if measurement.get("notes"):
                        measurement_row.notes = measurement["notes"]
            else:
                measurement_row = SoftwareMeasurements(
                    id=uuid.uuid4(),
                    software_product=software_row,
                    measurement=extracted_measurement_row,
                    capability_level=capability_level,
                    output_type=output_type,
                    verification_status=verification_status,
                    notes=measurement.get("notes")
                )

        measurement_row.save()
        saved_measurements.append({
            "extracted_measurement": measurement,
            "saved_measurement": measurement_row
        })

    return saved_measurements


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
            source_doi = normalize_doi(source_doi)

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
                source_row.doi = source_doi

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
                doi=source_doi,
                publication_date=publication_date if publication_date else None,
                description=source.get("description")
            )

        source_row.save()
        saved_sources.append(source_row)

    return saved_sources


def save_device_evidence(evidence_list, research_run, device_row=None, device_measurement_row=None):
    saved_evidence = []

    if (not device_row and not device_measurement_row) or not evidence_list or not research_run:
        return saved_evidence

    for evidence in evidence_list:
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

        existing_evidence_rows = DeviceEvidence.objects.filter(
            source=source_row,
            device_model=device_row or None,
            device_measurement=device_measurement_row or None
        )

        existing_evidence: DeviceEvidence | None = None
        for row in existing_evidence_rows:
            if (
                    normalize_claim_text(row.claim_title) == normalize_claim_text(claim_title)
                    and normalize_claim_text(row.claim_description) == normalize_claim_text(claim_description)
            ):
                existing_evidence = row
                break

        if existing_evidence:
            existing_evidence.claim_title = claim_title
            existing_evidence.claim_description = claim_description
            existing_evidence.evidence_direction = evidence_direction
            if evidence.get("evidence_excerpt"):
                existing_evidence.evidence_excerpt = evidence.get("evidence_excerpt")

            existing_evidence.save()
            saved_evidence.append(existing_evidence)

        else:
            evidence_row: DeviceEvidence = DeviceEvidence()
            if device_row:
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
            elif device_measurement_row:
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


def save_software_evidence(software_row, evidence_list, research_run):
    saved_evidence = []

    if not software_row or not evidence_list or not research_run:
        return saved_evidence

    for evidence in evidence_list:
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

        existing_evidence_rows = SoftwareEvidence.objects.filter(
            source=source_row,
            software_product=software_row
        )

        existing_evidence: SoftwareEvidence | None = None
        for row in existing_evidence_rows:
            if (
                    normalize_claim_text(row.claim_title) == normalize_claim_text(claim_title)
                    and normalize_claim_text(row.claim_description) == normalize_claim_text(claim_description)
            ):
                existing_evidence = row
                break

        if existing_evidence:
            existing_evidence.claim_title = claim_title
            existing_evidence.claim_description = claim_description
            existing_evidence.evidence_direction = evidence_direction
            if evidence.get("evidence_excerpt"):
                existing_evidence.evidence_excerpt = evidence.get("evidence_excerpt")

            existing_evidence.save()
            saved_evidence.append(existing_evidence)

        else:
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


def save_scientific_evidence(scientific_evidence, research_run):
    saved_evidence = []

    if not scientific_evidence or not research_run:
        return saved_evidence

    for evidence in scientific_evidence:
        title = evidence.get("title")
        doi = evidence.get("doi")
        source_url = evidence.get("source_url")

        if not title:
            continue

        # use DOI as a fallback URL when no source URL is provided
        if not source_url and doi:
            source_url = f"https://doi.org/{doi}"

        if not source_url:
            print(f"Skipping publication without URL or DOI: {title}")
            continue

        canonical_url = url_normalize(source_url)

        # find an existing source by DOI first, then canonical URL
        source_row = None

        if doi:
            doi = normalize_doi(doi)
            source_row = ResearchSources.objects.filter(doi=doi).first()

        if not source_row:
            source_row = ResearchSources.objects.filter(
                canonical_url=canonical_url
            ).first()

        # create a source if it doesn't exist
        if not source_row:
            source_row = ResearchSources(
                id=uuid.uuid4(),
                title=title,
                source_type=evidence.get("source_type") or "other",
                source_url=source_url,
                canonical_url=canonical_url,
                doi=doi or None
            )

        # update publication metadata
        source_row.title = title

        authors = evidence.get("authors")
        if authors:
            if isinstance(authors, list):
                source_row.author = ", ".join(authors)
            else:
                source_row.author = authors

        if doi:
            source_row.doi = doi

        publication_date = evidence.get("publication_date")
        if publication_date:
            source_row.publication_date = parse_date(publication_date)

        if evidence.get("journal"):
            source_row.journal = evidence["journal"]

        if evidence.get("evidence_type"):
            source_row.evidence_type = evidence["evidence_type"]

        if evidence.get("evidence_strength"):
            source_row.evidence_strength = evidence["evidence_strength"]

        # merge claims to preserve findings from previous research runs
        claims = evidence.get("claims_supported") or []
        existing_claims = source_row.claims_supported or []

        normalized_existing_claims = [
            normalize_claim_text(claim) for claim in existing_claims
        ]

        if isinstance(claims, list):
            for claim in claims:
                if not isinstance(claim, str):
                    continue

                normalized_claim = normalize_claim_text(claim)
                if normalized_claim and normalized_claim not in normalized_existing_claims:
                    existing_claims.append(claim)

        source_row.claims_supported = existing_claims

        source_row.save()

        # associate the source with the current research run
        save_research_run_sources(research_run, [source_row])

        saved_evidence.append(source_row)

    return saved_evidence
