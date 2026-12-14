import os
import json
import logging

from openai import OpenAI
from pathlib import Path

logger = logging.getLogger(__name__)

SCHEMA_PATH = Path(__file__).parent.parent / "biofeedback_response.json"

with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
    RESPONSE_SCHEMA = json.load(file)


REQUIRED_FIELDS = [
    "research_category",
    "research_query",
    "research_summary",
    "sources",
    "devices",
    "software",
    "measurements",
    "scientific_evidence"
]


def validate_extraction(data):
    """
    Validate the top-level JSON structure of the extracted research data
    """

    if not isinstance(data, dict):
        raise ValueError("Extractor response must be a JSON object.")

    missing_fields = REQUIRED_FIELDS - data.keys()

    if missing_fields:
        raise ValueError(f"Extractor response is missing fields: {sorted(missing_fields)}")

    array_fields = [
        "sources",
        "devices",
        "software",
        "measurements",
        "scientific_evidence",
    ]

    for field in array_fields:
        if not isinstance(data[field], list):
            raise ValueError(
                f"Expected '{field}' to be a list, "
                f"got {type(data[field]).__name__}."
            )

    string_fields = [
        "research_category",
        "research_query",
        "research_summary",
    ]

    for field in string_fields:
        if not isinstance(data[field], str):
            raise ValueError(
                f"Expected '{field}' to be a string."
            )

    return data


def extract_research(topic, search_results):
    """
        Pass Tavily web search results to GPT for summarization into accurate JSON schema
    """
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing from environment variables")

    if not isinstance(search_results, list):
        raise ValueError("Search results must be passed as a list")

    client = OpenAI(api_key=api_key)

    try:
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            instructions="""
                You are a scientific and medical technology research assistant.

                Extract factual findings from the supplied web search results.

                Your task is to identify and organize information about:
                    - Medical devices and biofeedback hardware
                    - Software, applications, and platforms
                    - Physiological measurements and parameters
                    - Device measurement capabilities
                    - Data interfaces, exports, APIs, and integrations
                    - Scientific publications and research evidence
                    - Pricing, when explicitly available

                Follow these rules carefully:
                1. Use only information supported by the supplied sources.
                2. Never invent specifications, prices, regulatory approvals, integrations, or measurement capabilities.
                3. Distinguish manufacturer claims from independent scientific evidence.
                4. Preserve source URLs for all findings.
                5. Use null for unavailable information where the schema permits it.
                6. Use only the enum values defined in the supplied JSON schema.
                7. Do not assume that a device supports a measurement simply because its sensors could theoretically measure it.
                8. Distinguish native measurement support from support through software or third-party integrations.
                9. Put measurement-specific supporting evidence inside the corresponding measurement_support object's evidence array.
                10. Put general device and software evidence in their respective evidence arrays.
                11. Preserve device data interfaces in data_interfaces.
                12. Preserve software integrations and pricing in their respective software fields.
                13. Put scientific publications and their details in scientific_evidence.
                14. Do not create duplicate sources or findings unnecessarily.
                15. Do not treat a search result snippet as stronger evidence than the underlying source supports.
                16. If a claim cannot be linked to a supplied source, do not include it.

                Return only information that fits the supplied structured schema.
            """,
            input=f"""
                Research topic: {topic}

                Search results:
                {json.dumps(search_results, ensure_ascii=False)}
                
                Extract the findings using the required JSON schema.
                Do not include unsupported claims.
            """,
            text={
                "format": {
                    "type": "json_schema",
                    "name": RESPONSE_SCHEMA["name"],
                    "schema": RESPONSE_SCHEMA["schema"],
                    "strict": RESPONSE_SCHEMA["strict"]
                }
            }
        )

        # check whether the response was incomplete
        if response.status == "incomplete":
            reason = (response.incomplete_details.reason if response.incomplete_details else "unknown")
            raise RuntimeError(
                f"OpenAI returned an incomplete response. Reason: {reason}"
            )

        # find the message in the response
        message = next(
            (item for item in response.output if item.type == "message"), None
        )

        if message is None:
            raise RuntimeError("OpenAI returned no message")

        # find the actual text or refusal content
        refusal = next(
            (item for item in message.content if item.type == "refusal"), None
        )

        if refusal:
            raise RuntimeError(f"OpenAI refused the extraction: {refusal.refusal}")

        output_text = next(
            (item.text for item in message.content if item.type == "output_text"), None
        )

        if not output_text:
            raise RuntimeError("OpenAI response did not contain structured output text")

        # parse the JSON response
        extracted_data = json.loads(output_text)

        # validate the extracted JSON
        validate_extraction(extracted_data)

        logger.info("Research extraction completed successfully for topic: %s",topic)
        return extracted_data

    except Exception as e:
        logger.exception("Research extraction failed for topic: %s",topic)
        raise
