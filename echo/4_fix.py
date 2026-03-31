import csv
import json
from datetime import datetime
from util import generate_id

INPUT_CSV = "data3_ready.csv"
OUTPUT_EVENTS = "events_3.json"

PROGRAM_ID = "Per7eJsB7En"
PROGRAM_STAGE_ID = "YVsaaEuDVBZ"

events = []

# DATA ELEMENTS DO TIPO DATE
DATE_ELEMENTS = {
    "HkNI1wCKfw0",
    "wYKa74v3TtW",
    "GaAGAWrTOaO",
    "xq5QyUvfb94",
    "zsAomIyT0m5"
}


def normalize_date(value):

    if not value:
        return None

    value = value.strip()

    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d",
        "%m/%d/%Y",
        "%m/%d/%y",
        "%m/%d/%Y %H:%M",
        "%m/%d/%Y %H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ"
    ]

    for fmt in formats:
        try:
            d = datetime.strptime(value, fmt)
            return d.strftime("%Y-%m-%d")
        except ValueError:
            pass

    return None


with open(INPUT_CSV, newline='', encoding="utf-8") as infile:
    reader = csv.DictReader(infile)

    for row in reader:

        org_unit = row["orgUnit"]
        tei = row["trackedEntityInstance"]

        data_values = []

        for key, value in row.items():

            if key in ["orgUnit", "trackedEntityInstance", "orgUnitName", "orgUnitCode"]:
                continue

            if not value or value.strip() == "":
                continue

            value = value.strip()

            # tenta converter para data (como no código antigo)
            normalized = normalize_date(value)

            # se for dataElement do tipo DATE
            if key in DATE_ELEMENTS:

                if not normalized:
                    print(f"⚠ Ignorado (data inválida) {key} -> {value}")
                    continue

                value = normalized

            else:
                # se nao for DATE mantém valor original
                if normalized:
                    value = normalized

            data_values.append({
                "dataElement": key,
                "value": value
            })

        if not data_values:
            continue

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

print(f"✔ {len(events)} eventos gerados em {OUTPUT_EVENTS}")