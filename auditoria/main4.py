import requests
import csv
from time import sleep

BASE_URL = "https://sisma.misau.gov.mz/rei/api"
USERNAME = "sdgts"
PASSWORD = "sd4Ever!"

PROGRAM_ID = "poORjulSx9q"

INPUT_FILE = "ids.txt"
OUTPUT_FILE = "orgunits_golive_corrected.csv"

auth = (USERNAME, PASSWORD)
headers = {"Accept": "application/json"}


def get_orgunit_info(org_id):
    url = f"{BASE_URL}/organisationUnits/{org_id}"
    params = {"fields": "id,name,code,parent[name]"}

    r = requests.get(url, params=params, auth=auth, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()


def get_golive_date(org_id):
    """
    Busca o primeiro EVENTO REAL do programa especificado
    Ordenado por eventDate (não created)
    """
    url = f"{BASE_URL}/events"
    params = {
        "ou": org_id,
        "program": PROGRAM_ID,
        "pageSize": 1,
        "order": "eventDate:asc",
        "fields": "eventDate"
    }

    try:
        r = requests.get(url, params=params, auth=auth, headers=headers, timeout=30)
        r.raise_for_status()
        data = r.json()

        events = data.get("events", [])
        if events:
            return events[0].get("eventDate")

        return None
    except Exception as e:
        print(f"Erro ao buscar eventos {org_id}: {e}")
        return None


def main():
    with open(INPUT_FILE, "r") as f:
        org_ids = [line.strip() for line in f if line.strip()]

    results = []

    for idx, org_id in enumerate(org_ids, 1):
        print(f"[{idx}/{len(org_ids)}] Processando {org_id}")

        try:
            org = get_orgunit_info(org_id)
            golive = get_golive_date(org_id)

            results.append({
                "code": org.get("code"),
                "name": org.get("name"),
                "district": org.get("parent", {}).get("name"),
                "go_live_date": golive
            })

        except Exception as e:
            print(f"Erro na orgUnit {org_id}: {e}")

        sleep(0.25)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["code", "name", "district", "go_live_date"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(results)

    print(f"\nCSV gerado com sucesso: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()