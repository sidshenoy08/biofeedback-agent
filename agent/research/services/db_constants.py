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
    "unverified": 0,
    "manufacturer_documented": 1,
    "independently_verified": 2
}

VALID_SOURCE_TYPES = {
    "manufacturer_manual",
    "manufacturer_website",
    "product_specification",
    "research_paper",
    "clinical_study",
    "regulatory_database",
    "independent_review",
    "vendor_listing",
    "other"
}

VALID_EVIDENCE_DIRECTIONS = {
    "supports",
    "contradicts",
    "neutral"
}