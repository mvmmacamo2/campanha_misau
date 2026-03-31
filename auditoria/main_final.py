import requests
import csv
from time import sleep

BASE_URL = "https://sisma.misau.gov.mz/rei/api"
USERNAME = "sdgts"
PASSWORD = "sd4Ever!"

PROGRAM_ID = "poORjulSx9q" # <-- obrigatório no teu servidor DHIS2
INPUT_FILE = "ids.txt"
OUTPUT_FILE = "orgunits.csv"

auth = (USERNAME, PASSWORD)
headers = {"Accept": "application/json"}


def get_orgunit_info(org_id):
    url = f"{BASE_URL}/organisationUnits/{org_id}"
    params = {
        "fields": "id,name,code,parent[name]"
    }

    r = requests.get(url, params=params, auth=auth, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()


def get_golive_created(org_id):
    """
    Busca o primeiro evento criado na orgUnit
    (usando created em vez de eventDate)
    """
    url = f"{BASE_URL}/events"
    params = {
        "ou": org_id,
        "program": PROGRAM_ID,
        "pageSize": 1,
        "order": "created:asc",
        "fields": "created"
    }

    try:
        r = requests.get(url, params=params, auth=auth, headers=headers, timeout=30)
        r.raise_for_status()
        data = r.json()

        events = data.get("events", [])
        if events:
            return events[0].get("created")

        return None
    except Exception as e:
        print(f"Erro eventos {org_id}: {e}")
        return None


def main():
    with open(INPUT_FILE, "r") as f:
        org_ids = [line.strip() for line in f if line.strip()]

    total = len(org_ids)
    results = []

    for idx, org_id in enumerate(org_ids, 1):
        print(f"[{idx}/{total}] Processando OrgUnit: {org_id}")

        try:
            org = get_orgunit_info(org_id)
            golive_created = get_golive_created(org_id)

            row = {
                "code": org.get("code"),
                "name": org.get("name"),
                "district": org.get("parent", {}).get("name"),
                "go_live_date": golive_created
            }

            results.append(row)

        except Exception as e:
            print(f"Erro na orgUnit {org_id}: {e}")

        # Proteção contra rate limit do DHIS2
        sleep(0.2)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["code", "name", "district", "go_live_date"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(results)

    print(f"\nCSV gerado com sucesso: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()