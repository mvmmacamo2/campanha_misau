import requests
import csv
from time import sleep

BASE_URL = "https://sisma.misau.gov.mz/rei/api"
USERNAME = "sdgts"
PASSWORD = "sd4Ever!"

INPUT_FILE = "ids.txt"
OUTPUT_FILE = "orgunits_with_golive.csv"

auth = (USERNAME, PASSWORD)
headers = {"Accept": "application/json"}


def get_orgunit_info(org_id):
    url = f"{BASE_URL}/organisationUnits/{org_id}"
    params = {
        "fields": "id,name,code,parent[name]"
    }

    try:
        r = requests.get(url, params=params, auth=auth, headers=headers, timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"Erro orgUnit {org_id}: {e}")
        return None


def get_golive_date_from_tei(org_id):
    """
    Busca o primeiro TrackedEntityInstance (mais antigo)
    """
    url = f"{BASE_URL}/trackedEntityInstances"
    params = {
        "program": "poORjulSx9q",
        "ou": org_id,
        "pageSize": 1,
        "order": "created:asc",
        "fields": "trackedEntityInstance,created"
    }

    try:
        r = requests.get(url, params=params, auth=auth, headers=headers, timeout=30)
        r.raise_for_status()
        data = r.json()

        teis = data.get("trackedEntityInstances", [])
        if teis:
            return teis[0].get("created")

        return None
    except Exception as e:
        print(f"Erro TEI {org_id}: {e}")
        return None


def main():
    with open(INPUT_FILE, "r") as f:
        org_ids = [line.strip() for line in f if line.strip()]

    rows = []

    for i, org_id in enumerate(org_ids, 1):
        print(f"[{i}/{len(org_ids)}] Processando: {org_id}")

        org_info = get_orgunit_info(org_id)
        if not org_info:
            continue

        golive_date = get_golive_date_from_tei(org_id)

        row = {
            "org_unit_id": org_id,
            "code": org_info.get("code"),
            "name": org_info.get("name"),
            "parent": org_info.get("parent", {}).get("name"),
            "go_live_date": golive_date
        }

        rows.append(row)

        # evitar sobrecarga no DHIS2
        sleep(0.3)

    # Export CSV
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["org_unit_id", "code", "name", "parent", "go_live_date"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(rows)

    print(f"\nCSV gerado: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()