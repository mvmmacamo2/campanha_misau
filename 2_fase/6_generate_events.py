import os
import json
from datetime import datetime, timedelta
from pathlib import Path
from constants import programStage, program
from helpers import save_json, read_json

# contador global
global_counter = 1

def generate_event_id() -> str:
    """Gera IDs únicos de evento com 11 caracteres (EVT#########)."""
    global global_counter
    event_id = f"EVT{global_counter:08d}"
    global_counter += 1
    return event_id

def generate_random_date():
    start_date = datetime(2024, 1, 1)
    end_date = datetime.now()
    delta = (end_date - start_date).days
    offset = (global_counter % delta) if delta > 0 else 0
    return (start_date + timedelta(days=offset)).strftime("%Y-%m-%d")

def create_events_from_merged(path, destiny_name):
    data = read_json(path)
    event_list = []

    for item in data:
        data_values = []
        org_unit = item.get("id")

        for key, value in item.items():
            if key != "id":
                if isinstance(value, str):
                    value = value.replace(",", "").strip()
                data_values.append({
                    "dataElement": key,
                    "value": value
                })

        new_event = {
            "event": generate_event_id(),
            "program": program,
            "orgUnit": org_unit,
            "eventDate": generate_random_date(),
            "programStage": programStage,
            "status": "COMPLETED",
            "dataValues": data_values
        }
        event_list.append(new_event)

    save_json(event_list, f"events/{destiny_name}.json")
    print(f"✅ {len(event_list)} eventos criados em events_metas/{destiny_name}.json")
    return event_list


if __name__ == "__main__":
    INPUT_DIR = "merged"
    OUTPUT_DIR = "events"

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for file_name in os.listdir(INPUT_DIR):
        if file_name.endswith(".json"):
            input_file = os.path.join(INPUT_DIR, file_name)
            base_name = Path(file_name).stem
            create_events_from_merged(input_file, base_name + "_events")
