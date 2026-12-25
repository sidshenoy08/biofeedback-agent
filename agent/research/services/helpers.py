import re
from datetime import date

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
