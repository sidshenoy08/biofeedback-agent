import json
import os
import django

from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "biofeedback_research.settings")
django.setup()

from research.services.research_agent import run_research
from research.services.db_writer import save_devices, save_software, save_measurements, save_device_measurements, \
    save_software_measurements, save_sources, create_research_run, save_research_run_sources, complete_research_run, save_device_evidence, save_device_measurement_evidence

DATA_DIR = Path(__file__).resolve().parent

if __name__ == "__main__":
    # result = run_research()
    # print(json.dumps(result, indent=4, ensure_ascii=False))
    with open(f"{DATA_DIR}/research/test_response.json", "r", encoding="utf-8") as file:
        data = json.load(file)

    topic = "Research wearable devices that measure heart rate variability (HRV) and provide biofeedback capabilities"

    devices = data.get("findings").get("devices")
    software_list = data.get("findings").get("software")
    measurements = data.get("findings").get("measurements")
    sources = data.get("findings").get("sources")

    research_run = create_research_run(topic)
    saved_sources = save_sources(sources)
    save_research_run_sources(research_run, saved_sources)

    save_measurements(measurements)

    saved_devices = []
    saved_device_measurements = []
    saved_device_evidence = []
    for device in devices:
        device_row = save_devices(device)

        if not device_row:
            continue

        saved_devices.append(device_row)

        device_measurements = save_device_measurements(device_row, device.get("measurements_supported"))
        device_evidence = save_device_evidence(device_row, device.get("evidence"), research_run)

        saved_device_evidence.extend(device_evidence)

        for item in device_measurements:
            measurement_row = item["device_measurement"]
            measurement_data = item["extracted_measurement"]

            save_device_measurement_evidence(
                measurement_row,
                measurement_data.get("evidence"),
                research_run
            )

            saved_device_measurements.append(measurement_row)

    # saved_devices = save_devices(devices)

    save_software(software_list)

    # for device in devices:
    #     device_measurements = save_device_measurements(device.get("model_name"), device.get("measurements_supported"))
    #     saved_device_measurements.extend(device_measurements)

    for software in software_list:
        save_software_measurements(software.get("software_name"), software.get("measurements_supported"))

    completed_research_run = complete_research_run(research_run=research_run, status="completed",
                                                   sources_found=len(saved_sources),
                                                   entities_extracted=len(devices) + len(software_list),
                                                   error_message=None)
