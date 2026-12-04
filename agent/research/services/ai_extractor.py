import os
import json

from openai import OpenAI
from pathlib import Path

SCHEMA_PATH = Path(__file__).parent / "biofeedback_response.json"

with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
    RESPONSE_SCHEMA = json.load(file)


def extract_research(topic, search_results):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing from environment variables.")

    client = OpenAI(api_key=api_key)

    try:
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
                """,
            input=f"""
                Research topic: {topic}

                Search results:
                {json.dumps(search_results, ensure_ascii=False)}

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

        if response.status == "incomplete" and response.incomplete_details.reason == "max_output_tokens":
            raise Exception("Incomplete response")

        message = next((item for item in response.output if item.type == "message"), None)
        model_response = message.content[0] if message and message.content else None

        if not model_response:
            raise Exception("No response content")

        if model_response.type == "refusal":
            print(model_response.refusal)
        elif model_response.type == "output_text":
            print(model_response.text)
            return json.loads(model_response.text)
        else:
            raise Exception("No response content")

    except Exception as e:
        print(e)
