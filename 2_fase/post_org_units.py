import sys
import requests
import json

from helpers import read_json, save_json


def post_events(origin_file, destination_response_name):
    # url = f'https://38.242.151.176/medicina/api/events'
    # url = f'https://ccu.misau.gov.mz/prod/api/events'
    url = f'https://ccu.misau.gov.mz/dev/api/metadata'

    api_headers = {
        # 'Authorization': 'Basic ' + BASE_AUTH,
        'Authorization': 'Basic ' + 'c2RndHM6c2Q0RXZlciE=',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    # new_events_final_result = read_json('nacala_velha_events.json')
    org_units = read_json(origin_file)

    # res = requests.post(url, data=json.dumps(
    #     {
    #         'events_metas': new_events_final_result
    #     }
    # ), headers=api_headers, verify=False)

    res = requests.post(url, data=json.dumps(org_units), headers=api_headers, verify=False)

    save_json(res.json(), f'response/{destination_response_name}.json')

    import_response = json.loads(res.text)
    print(import_response)
    # import_summary = import_response['response']
    import_summary = import_response

    print("==== Summary ====\n", "Imported - ", import_summary['imported'], "\nUpdated - ",
          import_summary['updated'],
          "\nIgnored - ", import_summary['ignored'], "\nDeleted - ", import_summary['deleted'])

    print("\n")


if __name__ == '__main__':
    post_events(
        # 'clean_orgs/liupo_orgUnit_updated2.json',
        'clean_orgs/liupo_orgUnit_updated.json',
        'liupo'
    )
    # post_events(sys.argv[1], sys.argv[2])
    # post_events(sys.argv[1], sys.argv[2])
