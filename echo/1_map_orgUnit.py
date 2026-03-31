import csv
import json

# ==============================
# CONFIGURAÇÕES
# ==============================

INPUT_CSV = "data3.csv"
ORG_UNITS_FILE = "orgUnitsEkho.json"
OUTPUT_CSV = "data3_mapped.csv"

# ==============================
# CARREGAR ORG UNITS
# ==============================

with open(ORG_UNITS_FILE, encoding="utf-8") as f:
    org_units_data = json.load(f)["organisationUnits"]

# Criar mapa (name + code → id)
org_unit_map = {}

for ou in org_units_data:
    name = ou.get("name", "").strip().lower()
    code = str(ou.get("code", "")).strip()
    ou_id = ou.get("id")

    if name and code:
        org_unit_map[(name, code)] = ou_id

print(f"✔ {len(org_unit_map)} OrgUnits carregadas")

# ==============================
# PROCESSAR CSV
# ==============================

with open(INPUT_CSV, newline='', encoding="utf-8") as infile, \
     open(OUTPUT_CSV, "w", newline='', encoding="utf-8") as outfile:

    reader = csv.DictReader(infile)

    # Acrescentar novo header
    fieldnames = reader.fieldnames + ["orgUnit"]

    writer = csv.DictWriter(outfile, fieldnames=fieldnames)
    writer.writeheader()

    not_found = 0

    for row in reader:
        name = row.get("orgUnitName", "").strip().lower()
        code = str(row.get("orgUnitCode", "")).strip()

        org_unit_id = org_unit_map.get((name, code))

        if not org_unit_id:
            print(f"❌ Não encontrada: {row.get('orgUnitName')} - {code}")
            not_found += 1
            row["orgUnit"] = ""
        else:
            row["orgUnit"] = org_unit_id

        writer.writerow(row)

print("✔ Processo concluído.")
print(f"⚠ OrgUnits não encontradas: {not_found}")