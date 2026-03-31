import json
import requests

DHIS2_URL = "https://dhis2.echomoz.org"
USERNAME = "sd"
PASSWORD = "sd4Ever!"

# EVENTS_FILE = "events.json"
EVENTS_FILE = "events_2.json"

session = requests.Session()
session.auth = (USERNAME, PASSWORD)
session.headers.update({"Content-Type": "application/json"})

with open(EVENTS_FILE, encoding="utf-8") as f:
    events_payload = json.load(f)

url = f"{DHIS2_URL}/api/events?strategy=CREATE_AND_UPDATE"
# print(events_payload)

response = session.post(url, json=events_payload)

# print("Status:", response.status_code)
print("Resposta:", response.json())
# print("Resposta2:", response.text)