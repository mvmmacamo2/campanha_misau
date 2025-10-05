import json

from constants import program, programStage
from helpers import read_json, save_json
from util import generate_id, generate_random_date


def create_nacala_events():
    data = read_json('nacala_velha.json')
    event_list = []

    for item in data:
        data_values = []

        # Loop through all keys except orgUnit and orgUnitName
        for key, value in item.items():
            if key not in ["orgUnit", "orgUnitName"]:
                # Optional: remove commas and convert to appropriate types
                if isinstance(value, str):
                    value = value.replace(",", "")
                data_values.append({
                    "dataElement": key,
                    "value": value
                })

        new_event = {
            "event": generate_id(),
            "program": program,
            "orgUnit": item["orgUnit"],
            "eventDate": generate_random_date(),
            "programStage": programStage,
            "status": "COMPLETED",
            "dataValues": data_values
        }

        event_list.append(new_event)

    save_json(event_list, 'nacala_velha_events.json')
    return event_list


def create_mussoril_events():
    data = read_json('mossuril.json')
    event_list = []

    for item in data:
        data_values = []

        # Loop through all keys except orgUnit and orgUnitName
        for key, value in item.items():
            if key not in ["orgUnit", "orgUnitName"]:
                # Optional: remove commas and convert to appropriate types
                if isinstance(value, str):
                    value = value.replace(",", "")
                data_values.append({
                    "dataElement": key,
                    "value": value
                })

        new_event = {
            "event": generate_id(),
            "program": program,
            "orgUnit": item["orgUnit"],
            "eventDate": generate_random_date(),
            "programStage": programStage,
            "status": "COMPLETED",
            "dataValues": data_values
        }

        event_list.append(new_event)

    save_json(event_list, 'mussoril_events.json')
    return event_list


if __name__ == "__main__":
    create_nacala_events()
    create_mussoril_events()