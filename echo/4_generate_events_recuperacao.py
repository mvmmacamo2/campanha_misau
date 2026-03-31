import csv
import json
from datetime import datetime

from util import generate_id

INPUT_CSV = "data3_ready.csv"
OUTPUT_EVENTS = "events.json"

PROGRAM_ID = "Per7eJsB7En"
PROGRAM_STAGE_ID = "YVsaaEuDVBZ"

events = []


def normalize_date_old(value):
    """Converte datas para yyyy-mm-dd se possível"""
    if not value:
        return value

    value = value.strip()

    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d",
        "%m/%d/%Y",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ"
    ]

    for fmt in formats:
        try:
            d = datetime.strptime(value, fmt)
            return d.strftime("%Y-%m-%d")
        except ValueError:
            pass

    return value  # se não for data, devolve original


def normalize_date(value):
    if not value:
        return value

    value = value.strip()

    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d",
        "%m/%d/%Y",
        "%Y-%m-%dT%H:%M:%S.%fZ",  # ISO format
        "%Y-%m-%dT%H:%M:%SZ"
    ]

    for fmt in formats:
        try:
            d = datetime.strptime(value, fmt)
            return d.strftime("%Y-%m-%d")
        except ValueError:
            pass

    return value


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

            value = normalize_date(value)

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
            "eventDate": "2025-12-01",
            "status": "COMPLETED",
            "dataValues": data_values
        }

        events.append(event)

with open(OUTPUT_EVENTS, "w", encoding="utf-8") as f:
    json.dump({"events": events}, f, indent=4)

print(f"✔ {len(events)} eventos gerados em events.json")
