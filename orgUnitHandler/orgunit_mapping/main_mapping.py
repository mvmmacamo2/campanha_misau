import requests
import csv
import json

# =========================
# CONFIGURAÇÃO
# =========================
BASE_URL = "https://ccu.misau.gov.mz/prod"
USERNAME = "interosd"
PASSWORD = "intero4Ever!"

DISTRICT_ID = "DGWPCkcrGy7"
UNIDADE_NAME = "unidades_caia"

# =========================
# FUNÇÃO PRINCIPAL
# =========================
def get_health_units(district_id):
    url = f"{BASE_URL}/api/organisationUnits"

    params = {
        "filter": f"path:like:{district_id}",
        "fields": "id,name,level",
        "paging": "false"
    }

    response = requests.get(url, params=params, auth=(USERNAME, PASSWORD))
    response.raise_for_status()

    data = response.json()

    # Filtrar apenas unidades sanitárias (normalmente nível mais baixo)
    org_units = data.get("organisationUnits", [])

    # Ajuste o nível conforme tua hierarquia (ex: nível 5 ou 6)
    health_units = [
        {"id": ou["id"], "name": ou["name"]}
        for ou in org_units
    ]

    return health_units


# =========================
# SALVAR JSON
# =========================
def save_json(data, filename="unidades.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


# =========================
# SALVAR CSV
# =========================
def save_csv(data, filename=f"{UNIDADE_NAME}.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "name"])
        writer.writeheader()
        writer.writerows(data)


# =========================
# EXECUÇÃO
# =========================
if __name__ == "__main__":
    unidades = get_health_units(DISTRICT_ID)

    print(f"Total encontrado: {len(unidades)}")

    save_json(unidades)
    save_csv(unidades)

    print("Arquivos gerados com sucesso!")