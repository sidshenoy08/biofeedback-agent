import os
import json
from openai import OpenAI


def extract_research(topic, search_results):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing from environment variables.")

    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        instructions="""
            You are a scientific and medical technology research assistant.

            Extract factual findings from the supplied web search results.

            Identify:
                - Medical devices and hardware
                - Software, applications, and platforms
                - Tests and assessment methods
                - Measurements and parameters
                - Sensors and technologies
                - Data exports, APIs, and integrations
                - Pricing, when explicitly available
                - Scientific publications and evidence

            Rules:
                1. Use only information supported by the supplied sources.
                2. Never invent specifications, prices, regulatory approvals, or capabilities.
                3. Distinguish manufacturer claims from independent scientific evidence.
                4. Preserve the source URL for every finding.
                5. Mark information that requires verification.
                6. Use null when information is not available.
                7. Return valid JSON only.
            """,
        input=f"""
            Research topic: {topic}

            Search results:
            {json.dumps(search_results, ensure_ascii=False)}

            Return this JSON structure:

            {{
                "topic": "",
                "summary": "",
                "devices": [],
                "software": [],
                "tests": [],
                "measurements": [],
                "scientific_evidence": [],
                "integrations": [],
                "pricing": [],
                "unverified_questions": []
            }}

            Each device should include:
            name, manufacturer, description, measurements,
            sensors, capabilities, regulatory_status, source_url.

            Each software item should include:
            name, manufacturer, description, platforms,
            measurements, integrations, pricing, source_url.

            Each test should include:
            name, method, purpose, measurements, source_url.

            Each scientific evidence item should include:
            title, authors, publication_date, doi,
            main_finding, evidence_type, source_url.

            Do not include unsupported claims.
        """
    )

    try:
        return json.loads(response.output_text)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"OpenAI did not return valid JSON: {response.output_text}"
        ) from error