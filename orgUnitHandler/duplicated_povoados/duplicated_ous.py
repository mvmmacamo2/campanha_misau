import requests
import json
from collections import defaultdict
from pathlib import Path

# ================== CONFIGURAÇÃO ==================

BASE_URL = "https://ccu.misau.gov.mz/prod/api/organisationUnits.json"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

AUTH = ("sdgts", "sd4Ever!")  # ⚠️ usa API Token se possível

session = requests.Session()
session.auth = AUTH
session.headers.update({
    "Accept": "application/json"
})

# ==================================================


def normalize_name(name: str) -> str:
    """Normaliza nomes para comparação"""
    return " ".join(name.strip().lower().split())


# --------------------------------------------------
# 1️⃣ Buscar CS (nível 6) pertencentes ao distrito
# --------------------------------------------------
def fetch_cs_of_district(district_id: str):
    params = {
        "filter": [
            "level:eq:6",
            f"path:like:/{district_id}/"
        ],
        "fields": "id,name,path,level",
        "paging": "false"
    }

    r = session.get(BASE_URL, params=params, timeout=30)
    r.raise_for_status()

    cs_list = r.json().get("organisationUnits", [])

    # Segurança extra: garantir que pertencem ao distrito
    return [
        cs for cs in cs_list
        if f"/{district_id}/" in cs.get("path", "")
    ]


# --------------------------------------------------
# 2️⃣ Buscar povoados (nível 7) de um CS
# --------------------------------------------------
def fetch_level7_of_cs(cs_id: str):
    params = {
        "filter": [
            "level:eq:7",
            f"parent.id:eq:{cs_id}"
        ],
        "fields": "id,name,parent[id,name],path",
        "paging": "false"
    }

    r = session.get(BASE_URL, params=params, timeout=30)
    r.raise_for_status()

    return r.json().get("organisationUnits", [])


# --------------------------------------------------
# 3️⃣ Processar distrito completo
# --------------------------------------------------
def process_district(district_id: str):
    cs_list = fetch_cs_of_district(district_id)

    result = {
        "districtOu": district_id,
        "healthFacilities": []
    }

    for cs in cs_list:
        cs_id = cs["id"]
        cs_name = cs["name"]

        povoados = fetch_level7_of_cs(cs_id)

        grouped = defaultdict(list)

        for ou in povoados:
            normalized = normalize_name(ou["name"])
            grouped[normalized].append({
                "id": ou["id"],
                "name": ou["name"]
            })

        duplicates = [
            {
                "name": name,
                "items": items
            }
            for name, items in grouped.items()
            if len(items) > 1
        ]

        if duplicates:
            result["healthFacilities"].append({
                "cs_id": cs_id,
                "cs_name": cs_name,
                "duplicates": duplicates
            })

    return result


# --------------------------------------------------
# 4️⃣ Processar vários distritos
# --------------------------------------------------
def process_multiple_districts(district_ids):
    for district_id in district_ids:
        print(f"📍 Processando distrito: {district_id}")

        data = process_district(district_id)

        output_file = OUTPUT_DIR / f"duplicates_{district_id}.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"✅ Ficheiro criado: {output_file}")


# --------------------------------------------------
# 🚀 EXECUÇÃO
# --------------------------------------------------
if __name__ == "__main__":
    # DISTRICTS = [
    #     "Oo8zGki9sf8",
    #     "wxo5gNEFn6p",
    #     "CrPF2QzRGro",
    #     "WTTiCec41WV",
    #     "tio92Vh9nTX",
    #     "wD1FI1DIiTe",
    #     "sxdqiJT18IA",
    #     "LOSE8XWsNBC",
    #     "rKAEsk6vlvx",
    #     "I9KQHKLulPM",
    #     "ee2YqfVdyjy",
    # ]
    DISTRICTS = [
        "pCHHjrIRkNH"
    ]

    process_multiple_districts(DISTRICTS)
