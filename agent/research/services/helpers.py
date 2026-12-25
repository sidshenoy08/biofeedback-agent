import re
from datetime import date
from url_normalize import url_normalize

from ..models import *


def normalize_measurement_name(name):
    name = name.lower().strip()
    name = re.sub(r"\([^)]*\)", "", name)
    name = re.sub(r"[^a-z0-9\s]", " ", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip()


def parse_date(date_stamp):
    if not date_stamp:
        return None

    try:
        # handle YYYY-MM - incomplete
        if len(date_stamp) == 7:
            return date.fromisoformat(date_stamp + "-01")

        # handle YYYY-MM-DD - complete
        return date.fromisoformat(date_stamp)

    except (ValueError, TypeError):
        print(f"Invalid date: {date_stamp}")
        return None


def get_no_sources(research_run):
    no_sources = ResearchRunSources.objects.filter(research_run=research_run).count()
    return no_sources


def normalize_claim_text(value):
    if not isinstance(value, str):
        return ""

    value = value.strip().lower()
    value = re.sub(r"\s+", " ", value)

    return value


def normalize_doi(doi):
    if not isinstance(doi, str):
        return None

    doi = doi.strip().lower()

    # remove DOI URL prefixes
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)

    # remove optional DOI prefix
    doi = re.sub(r"^doi:\s*", "", doi)

    # remove trailing punctuation
    doi = doi.rstrip(".,; ")

    return doi or None


def normalize(value):
    if not isinstance(value, str):
        return ""
    return " ".join(value.strip().lower().split())


def find_unique_device_match(candidates, field, value):
    if not value:
        return None

    matches = [
        row for row in candidates
        if normalize(getattr(row, field)) == value
    ]

    # return a match if it is unambiguous
    return matches[0] if len(matches) == 1 else None

def find_unique_software_match(candidates, field, value, url_field=False):
    if not value:
        return None

    matches = []

    for row in candidates:
        existing_value = getattr(row, field)

        if url_field:
            existing_value = url_normalize(existing_value) if existing_value else None
        else:
            existing_value = normalize(existing_value)

        if existing_value == value:
            matches.append(row)

    return matches[0] if len(matches) == 1 else None