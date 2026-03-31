# import sys
# import requests
# import json
#
# from helpers import read_json, save_json
#
#
# def post_events(origin_file, destination_response_name):
#     # url = f'https://38.242.151.176/medicina/api/events'
#     url = f'https://ccu.misau.gov.mz/prod/api/events'
#
#     api_headers = {
#         # 'Authorization': 'Basic ' + BASE_AUTH,
#         'Authorization': 'Basic ' + 'c2RndHM6c2Q0RXZlciE=',
#         'Accept': 'application/json',
#         'Content-Type': 'application/json'
#     }
#
#     # new_events_final_result = read_json('nacala_velha_events.json')
#     new_events_final_result = read_json(origin_file)
#
#     res = requests.post(url, data=json.dumps(
#         {
#             'events_metas': new_events_final_result
#         }
#     ), headers=api_headers, verify=False)
#
#     save_json(res.json(), f'response/{destination_response_name}.json')
#
#     import_response = json.loads(res.text)
#     import_summary = import_response['response']
#
#     print("==== Summary ====\n", "Imported - ", import_summary['imported'], "\nUpdated - ",
#           import_summary['updated'],
#           "\nIgnored - ", import_summary['ignored'], "\nDeleted - ", import_summary['deleted'])
#
#     print("\n")
#
#
# if __name__ == '__main__':
#     post_events(
#         'events_metas/nacala_events.json',
#         'nacala_response'
#     )
#     # post_events(sys.argv[1], sys.argv[2])
#     # post_events(sys.argv[1], sys.argv[2])


import os
import json
import requests
from helpers import read_json, save_json


def post_events_from_folder(events_dir="events_test", response_dir="events_response"):
    """
    Reads all JSON files in `events_dir`, posts them to the DHIS2 events_metas API,
    and saves responses to `response_dir`.
    """

    url = "https://ccu.misau.gov.mz/prod/api/events"
    os.makedirs(response_dir, exist_ok=True)

    headers = {
        'Authorization': 'Basic c2RndHM6c2Q0RXZlciE=',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    files = [f for f in os.listdir(events_dir) if f.endswith(".json")]
    if not files:
        print(f"⚠️ No JSON files found in '{events_dir}'")
        return

    for file_name in files:
        file_path = os.path.join(events_dir, file_name)
        print(f"\n📤 Sending {file_path} ...")

        try:
            data = read_json(file_path)
        except Exception as e:
            print(f"❌ Could not read {file_name}: {e}")
            continue

        # If the file already contains a dict like {"events_metas": [...]} use it as-is
        if isinstance(data, dict) and "events_metas" in data:
            payload = data
        else:
            payload = {"events_metas": data}

        try:
            res = requests.post(url, data=json.dumps(payload), headers=headers, verify=False)
            res_json = res.json()
        except Exception as e:
            print(f"❌ Request failed for {file_name}: {e}")
            continue

        # Save the response JSON
        response_path = os.path.join(response_dir, f"{os.path.splitext(file_name)[0]}_response.json")
        save_json(res_json, response_path)
        print(f"💾 Response saved in {response_path}")

        # Print summary info if available
        try:
            response = res_json.get("response", res_json)
            imported = response.get("imported", 0)
            updated = response.get("updated", 0)
            ignored = response.get("ignored", 0)
            deleted = response.get("deleted", 0)
            status = response.get("status", "UNKNOWN")

            print(f"✅ Import Summary [{status}]: imported={imported}, updated={updated}, ignored={ignored}, deleted={deleted}")
        except Exception:
            print(f"⚠️ Could not parse response summary for {file_name}")


if __name__ == "__main__":
    post_events_from_folder("events_test", "events_response")
