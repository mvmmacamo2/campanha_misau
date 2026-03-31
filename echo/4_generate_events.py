import csv
import json
from datetime import datetime

from util import generate_id

INPUT_CSV = "data3_ready.csv"
OUTPUT_EVENTS = "events.json"

PROGRAM_ID = "Per7eJsB7En"
PROGRAM_STAGE_ID = "YVsaaEuDVBZ"

events = []

with open(INPUT_CSV, newline='', encoding="utf-8") as infile:
    reader = csv.DictReader(infile)

    for row in reader:
        org_unit = row["orgUnit"]
        tei = row["trackedEntityInstance"]

        data_values = []

        for key, value in row.items():
            if key in ["orgUnit", "trackedEntityInstance", "orgUnitName", "orgUnitCode"]:
                continue

            if value.strip() == "":
                continue

            data_values.append({
                "dataElement": key,
                "value": value
            })

        event = {
            "program": PROGRAM_ID,
            "programStage": PROGRAM_STAGE_ID,
            "orgUnit": org_unit,
            "event": generate_id(),
            "trackedEntityInstance": tei,
            "attributeOptionCombo": "DcbtgwkhFxr",
            # "attributeOptionCombo": "default",
            # "eventDate": datetime.today().strftime("%Y-%m-%d"),
            "eventDate": "2025-12-01",
            "status": "COMPLETED",
            "dataValues": data_values
        }

        events.append(event)

with open(OUTPUT_EVENTS, "w", encoding="utf-8") as f:
    json.dump({"events": events}, f, indent=4)

print(f"✔ {len(events)} eventos gerados em events.json")