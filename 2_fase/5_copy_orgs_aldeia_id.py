import os
import json
from pathlib import Path

DATA_DIR = Path("data")
DESTINY_DIR = Path("destiny")
OUTPUT_DIR = Path("merged")

os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_orgunit_map(orgunit_file):
    """Lê um arquivo orgUnit e cria um mapa aldeia_name -> id (apenas level=7)."""
    mapping = {}
    with open(orgunit_file, "r", encoding="utf-8") as f:
        org_data = json.load(f)
    for ou in org_data.get("organisationUnits", []):
        if ou.get("level") == 7:
            mapping[ou["name"].strip().upper()] = ou["id"]
    return mapping

def process_file(data_file, orgunit_file, output_file):
    data = json.load(open(data_file, "r", encoding="utf-8"))
    mapping = load_orgunit_map(orgunit_file)

    results = []
    for item in data:
        aldeia = item.get("aldeia", "").strip().upper()
        if aldeia in mapping:
            new_item = {
                "id": mapping[aldeia]
            }
            for k, v in item.items():
                if k not in ["posto", "localidade", "unidadeSanitaria", "unidadeSanitariaName", "aldeia"]:
                    new_item[k] = v
            results.append(new_item)
        else:
            print(f"⚠️ Aldeia '{aldeia}' não encontrada no {orgunit_file}")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
    print(f"✅ Gerado: {output_file} ({len(results)} registros)")

if __name__ == "__main__":
    for data_file in DATA_DIR.glob("*.json"):
        base_name = data_file.stem
        orgunit_file = DESTINY_DIR / f"{base_name}_orgUnit.json"
        if orgunit_file.exists():
            output_file = OUTPUT_DIR / f"{base_name}_merged.json"
            process_file(data_file, orgunit_file, output_file)
        else:
            print(f"⚠️ OrgUnit correspondente não encontrado para {data_file}")
