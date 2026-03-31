import requests
import csv
from time import sleep

# Configurações
BASE_URL = "https://sisma.misau.gov.mz/rei/api"
USERNAME = "sdgts"
PASSWORD = "sd4Ever!"
INPUT_FILE = "ids.txt"
OUTPUT_FILE = "orgunits.csv"

# Headers (boa prática para DHIS2)
headers = {
    "Accept": "application/json"
}

def fetch_orgunit(org_id):
    url = f"{BASE_URL}/organisationUnits/{org_id}"
    params = {
        "fields": "name,code,parent[name]"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            auth=(USERNAME, PASSWORD),
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro ao buscar {org_id}: {e}")
        return None


def main():
    # Ler IDs do ficheiro
    with open(INPUT_FILE, "r") as f:
        org_ids = [line.strip() for line in f if line.strip()]

    results = []

    for org_id in org_ids:
        print(f"Buscando orgUnit: {org_id}")
        data = fetch_orgunit(org_id)

        if data:
            code = data.get("code", "")
            name = data.get("name", "")
            parent_name = data.get("parent", {}).get("name", "")

            results.append({
                "id": org_id,
                "code": code,
                "name": name,
                "district": parent_name
            })

        # Pequeno delay para não sobrecarregar a API
        sleep(0.2)

    # Escrever CSV
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as csvfile:
        # fieldnames = ["id", "code", "name", "parent_name"]
        fieldnames = ["id", "code", "name", "district"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(results)

    print(f"\nCSV gerado com sucesso: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()