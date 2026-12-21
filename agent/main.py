import json
import os
import django

from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "biofeedback_research.settings")
django.setup()

from research.services.research_agent import run_research
from research.services.db_writer import save_devices, save_software, save_measurements, save_device_measurements, save_software_measurements, save_sources

DATA_DIR = Path(__file__).resolve().parent

if __name__ == "__main__":
    # result = run_research()
    # print(json.dumps(result, indent=4, ensure_ascii=False))
    with open(f"{DATA_DIR}/research/test_response.json", "r", encoding="utf-8") as file:
        data = json.load(file)

    devices = data.get("findings").get("devices")
    software_list = data.get("findings").get("software")
    measurements = data.get("findings").get("measurements")
    sources = data.get("findings").get("sources")

    save_devices(devices)
    save_software(software_list)
    save_measurements(measurements)
    save_sources(sources)

    for device in devices:
        save_device_measurements(device.get("model_name"), device.get("measurements_supported"))

    for software in software_list:
        save_software_measurements(software.get("software_name"), software.get("measurements_supported"))
