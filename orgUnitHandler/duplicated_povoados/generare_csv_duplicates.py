import json
import csv
from pathlib import Path

# ================== CONFIGURAÇÃO ==================

INPUT_DIR = Path("output")          # pasta onde estão os JSON
CSV_DIR = Path("csv_output")        # pasta dos CSV
CSV_DIR.mkdir(exist_ok=True)

NATIONAL_CSV = CSV_DIR / "duplicates_nacional.csv"

# Mapeamento opcional de nomes de distritos
DISTRICT_NAME_MAP_OLD = {
    "WTTiCec41WV": "Maganja da Costa",
    "tio92Vh9nTX": "Angoche",
    "Oo8zGki9sf8": "Outro Distrito"
}
# DISTRICT_NAME_MAP = {
#     "WTTiCec41WV": "Maganja da Costa",
#     "tio92Vh9nTX": "Lugela",
#     "wD1FI1DIiTe": "Luabo",
#     "Oo8zGki9sf8": "Mocuba",
#     "I9KQHKLulPM": "Chinde",
#     "sxdqiJT18IA": "Inhassunge",
#     "LOSE8XWsNBC": "Gilé",
#     "wxo5gNEFn6p": "Pebane",
#     "rKAEsk6vlvx": "Derre",
#     "ee2YqfVdyjy": "ILE",
#     "CrPF2QzRGro": "Mocubela",
# }

DISTRICT_NAME_MAP = {
    "pCHHjrIRkNH": "Memba",
}

FIELDS = [
    "distrito",
    "distritoNome",
    "unidadeSanitaria",
    "unidadeSanitariaNome",
    "povoadoNome",
    "povoadoId"
]

# ==================================================


def process_json_file(json_file: Path):
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    district_id = data.get("districtOu")
    district_name = DISTRICT_NAME_MAP.get(district_id, "")

    rows = []

    for hf in data.get("healthFacilities", []):
        cs_id = hf["cs_id"]
        cs_name = hf["cs_name"]

        for duplicate in hf.get("duplicates", []):
            povoado_nome = duplicate["name"]

            for item in duplicate.get("items", []):
                rows.append({
                    "distrito": district_id,
                    "distritoNome": district_name,
                    "unidadeSanitaria": cs_id,
                    "unidadeSanitariaNome": cs_name,
                    "povoadoNome": povoado_nome,
                    "povoadoId": item["id"]
                })

    return district_id, rows


def write_csv(file_path: Path, rows: list):
    with open(file_path, "w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def generate_all_csvs():
    national_rows = []

    json_files = list(INPUT_DIR.glob("duplicates_*.json"))

    if not json_files:
        print("⚠️ Nenhum ficheiro JSON encontrado na pasta output/")
        return

    for json_file in json_files:
        print(f"📄 Processando {json_file.name}")

        district_id, rows = process_json_file(json_file)

        if not rows:
            print(f"ℹ️ Sem duplicados para {district_id}")
            continue

        district_csv = CSV_DIR / f"duplicates_{district_id}.csv"
        write_csv(district_csv, rows)
        print(f"✅ CSV do distrito criado: {district_csv}")

        national_rows.extend(rows)

    if national_rows:
        write_csv(NATIONAL_CSV, national_rows)
        print(f"🇲🇿 CSV nacional criado: {NATIONAL_CSV}")
    else:
        print("ℹ️ Nenhum dado para CSV nacional")


# ================== EXECUÇÃO ==================

if __name__ == "__main__":
    generate_all_csvs()
