from constants import BASE_AUTH
import requests
import json
from helpers import read_json, save_json


def post_nacala_events():
    url = f'https://38.242.151.176/medicina/api/events'

    api_headers = {'Authorization': 'Basic ' + BASE_AUTH, 'Accept': 'application/json',
                   'Content-Type': 'application/json'}

    new_events_final_result = read_json('nacala_velha_events.json')

    res = requests.post(url, data=json.dumps(
        {
            'events_metas': new_events_final_result
        }
    ), headers=api_headers, verify=False)

    save_json(res.json(), 'response_nacala_events.json')

    import_response = json.loads(res.text)
    import_summary = import_response['response']

    print("==== Summary ====\n", "Imported - ", import_summary['imported'], "\nUpdated - ",
          import_summary['updated'],
          "\nIgnored - ", import_summary['ignored'], "\nDeleted - ", import_summary['deleted'])

    print("\n")


def post_mussoril_events():
    url = f'https://38.242.151.176/medicina/api/events'

    api_headers = {'Authorization': 'Basic ' + BASE_AUTH, 'Accept': 'application/json',
                   'Content-Type': 'application/json'}

    new_events_final_result = read_json('mussoril_events.json')

    res = requests.post(url, data=json.dumps(
        {
            'events_metas': new_events_final_result
        }
    ), headers=api_headers, verify=False)

    save_json(res.json(), 'response_mussoril_events.json')

    import_response = json.loads(res.text)
    import_summary = import_response['response']

    print("==== Summary ====\n", "Imported - ", import_summary['imported'], "\nUpdated - ",
          import_summary['updated'],
          "\nIgnored - ", import_summary['ignored'], "\nDeleted - ", import_summary['deleted'])

    print("\n")


def post_events(origin_file, destination_response_name):
    # url = f'https://38.242.151.176/medicina/api/events'
    # url = f'https://ccu.misau.gov.mz/prod/api/events'
    url = f'https://ccu.misau.gov.mz/treino/api/events'

    api_headers = {
        # 'Authorization': 'Basic ' + BASE_AUTH,
        'Authorization': 'Basic ' + 'c2RndHM6c2Q0RXZlciE=',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    # new_events_final_result = read_json('nacala_velha_events.json')
    new_events_final_result = read_json(origin_file)

    res = requests.post(url, data=json.dumps(
        {
            'events_metas': new_events_final_result
        }
    ), headers=api_headers, verify=False)

    save_json(res.json(), f'response/{destination_response_name}.json')

    import_response = json.loads(res.text)
    import_summary = import_response['response']

    print("==== Summary ====\n", "Imported - ", import_summary['imported'], "\nUpdated - ",
          import_summary['updated'],
          "\nIgnored - ", import_summary['ignored'], "\nDeleted - ", import_summary['deleted'])

    print("\n")


if __name__ == "__main__":
    post_events(
        'liupo_backup/liupo_events.json',
        'events_response'
    )

    # post_nacala_events()
    # post_mussoril_events()
    # post_events(
    #     'events_metas/nacala_velha_events_28_08_2025.json',
    #     'nacala_velha_response_28_08_2025'
    # )

    # post_events(
    #     'events_metas/musorril_events.json',
    #     'mussoril_response'
    # )

    # post_events(
    #     'events_metas/nacala_events.json',
    #     'nacala_response'
    # )

