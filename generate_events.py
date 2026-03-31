from constants import programStage, program
from helpers import save_json, read_json
from util import generate_random_date, generate_mussori_id, generate_nacala_id


def create_mussoril_events():
    data = read_json('mossuril.json')
    event_list = []

    for i, item in enumerate(data, start=1):
        data_values = []

        for key, value in item.items():
            if key not in ["orgUnit", "orgUnitName"]:
                if isinstance(value, str):
                    value = value.replace(",", "")
                data_values.append({
                    "dataElement": key,
                    "value": value
                })

        new_event = {
            "event": generate_mussori_id(i),  # ID sequencial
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


def create_nacala_events():
    data = read_json('nacala_velha.json')
    event_list = []

    for i, item in enumerate(data, start=1):
        data_values = []

        for key, value in item.items():
            if key not in ["orgUnit", "orgUnitName"]:
                if isinstance(value, str):
                    value = value.replace(",", "")
                data_values.append({
                    "dataElement": key,
                    "value": value
                })

        new_event = {
            "event": generate_nacala_id(i),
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


def create_events_nacala(path, destiny_name):
    data = read_json(path)
    event_list = []

    for i, item in enumerate(data, start=1):
        data_values = []

        for key, value in item.items():
            if key not in ["orgUnit", "orgUnitName"]:
                if isinstance(value, str):
                    value = value.replace(",", "")
                data_values.append({
                    "dataElement": key,
                    "value": value
                })

        new_event = {
            "event": generate_nacala_id(i),
            "program": program,
            "orgUnit": item["orgUnit"],
            "eventDate": generate_random_date(),
            "programStage": programStage,
            "status": "COMPLETED",
            "dataValues": data_values
        }

        event_list.append(new_event)

    save_json(event_list, f'events/{destiny_name}.json')
    return event_list

def create_events_mussoril(path, destiny_name):
    data = read_json(path)
    event_list = []

    for i, item in enumerate(data, start=1):
        data_values = []

        for key, value in item.items():
            if key not in ["orgUnit", "orgUnitName"]:
                if isinstance(value, str):
                    value = value.replace(",", "")
                data_values.append({
                    "dataElement": key,
                    "value": value
                })

        new_event = {
            "event": generate_mussori_id(i),
            "program": program,
            "orgUnit": item["orgUnit"],
            "eventDate": generate_random_date(),
            "programStage": programStage,
            "status": "COMPLETED",
            "dataValues": data_values
        }

        event_list.append(new_event)

    save_json(event_list, f'events/{destiny_name}.json')
    return event_list


def create_events_rapale(path, destiny_name):
    data = read_json(path)
    event_list = []

    for i, item in enumerate(data, start=1):
        data_values = []

        for key, value in item.items():
            if key not in ["orgUnit", "orgUnitName"]:
                if isinstance(value, str):
                    value = value.replace(",", "")
                data_values.append({
                    "dataElement": key,
                    "value": value
                })

        new_event = {
            "event": generate_mussori_id(i),
            "program": program,
            "orgUnit": item["orgUnit"],
            "eventDate": generate_random_date(),
            "programStage": programStage,
            "status": "COMPLETED",
            "dataValues": data_values
        }

        event_list.append(new_event)

    save_json(event_list, f'events/{destiny_name}.json')
    return event_list


if __name__ == "__main__":
    # create_mussoril_events()
    # create_nacala_events()
    create_events_nacala(
        'data/old/nacala.json',
        'nacala_events'
    )
    create_events_mussoril(
        'data/old/mussoril.json',
        'musorril_events'
    )
