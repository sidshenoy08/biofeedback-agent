import json
import os
import django

from pathlib import Path
from django.db import transaction

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "biofeedback_research.settings")
django.setup()

from research.services.research_agent import run_research
from research.services.db_writer import *
from research.services.helpers import get_no_sources

DATA_DIR = Path(__file__).resolve().parent

if __name__ == "__main__":
    # result = run_research()
    # print(json.dumps(result, indent=4, ensure_ascii=False))
    with open(f"{DATA_DIR}/research/test_response.json", "r", encoding="utf-8") as file:
        data = json.load(file)

    topic = "Research wearable devices that measure heart rate variability (HRV) and provide biofeedback capabilities"

    findings = data.get("findings") or {}

    devices = findings.get("devices") or []
    software_list = findings.get("software") or []
    measurements = findings.get("measurements") or []

    research_run = create_research_run(topic)

    try:
        with transaction.atomic():
            saved_measurements = save_measurements(measurements)

            sources = findings.get("sources") or []
            saved_sources = save_sources(sources)
            save_research_run_sources(research_run, saved_sources)

            scientific_evidence = findings.get("scientific_evidence") or []
            saved_scientific_evidence = save_scientific_evidence(
                scientific_evidence,
                research_run
            )

            saved_devices = []
            saved_device_measurements = []
            saved_device_evidence = []
            for device in devices:
                device_row = save_devices(device)

                if not device_row:
                    continue

                saved_devices.append(device_row)

                device_measurements = save_entity_measurements(device.get("measurements_supported"), device_row=device_row, software_row=None)
                device_evidence = save_device_evidence(
                    evidence_list=device.get("evidence"),
                    research_run=research_run,
                    device_row=device_row,
                    device_measurement_row=None
                )

                saved_device_evidence.extend(device_evidence)

                for item in device_measurements:
                    measurement_row = item["saved_measurement"]
                    measurement_data = item["extracted_measurement"]

                    measurement_evidence = save_device_evidence(
                        evidence_list=measurement_data.get("evidence"),
                        research_run=research_run,
                        device_row=None,
                        device_measurement_row=measurement_row
                    )

                    saved_device_measurements.append(measurement_row)
                    saved_device_evidence.extend(measurement_evidence)

            # raise RuntimeError("Testing transaction rollback")

            saved_software = []
            saved_software_measurements = []
            saved_software_evidence = []

            for software in software_list:
                software_row = save_software(software)

                if not software_row:
                    continue

                saved_software.append(software_row)

                software_measurements = save_entity_measurements(software.get("measurements_supported"), device_row=None, software_row=software_row)
                software_evidence = save_software_evidence(
                    software_row=software_row,
                    evidence_list=software.get("evidence"),
                    research_run=research_run
                )

                saved_software_evidence.extend(software_evidence)

                for item in software_measurements:
                    measurement_row = item["saved_measurement"]
                    measurement_data = item["extracted_measurement"]

                    measurement_evidence = save_software_evidence(
                        software_row=software_row,
                        evidence_list=measurement_data.get("evidence"),
                        research_run=research_run
                    )

                    saved_software_measurements.append(measurement_row)
                    saved_software_evidence.extend(measurement_evidence)

            completed_research_run = complete_research_run(research_run=research_run, status="completed",
                                                   sources_found=get_no_sources(research_run),
                                                   entities_extracted=len(devices) + len(software_list),
                                                   error_message=None)
    except Exception as e:
        completed_research_run = complete_research_run(research_run=research_run, status="failed",
                                                       sources_found=0,
                                                       entities_extracted=0,
                                                       error_message=str(e))
        raise