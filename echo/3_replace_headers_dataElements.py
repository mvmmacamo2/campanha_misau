import csv
import json

INPUT_CSV = "data3_with_tei.csv"
DATA_ELEMENTS_FILE = "dataElements.json"
OUTPUT_CSV = "data3_ready.csv"

# ==============================
# Carregar Data Elements
# ==============================

with open(DATA_ELEMENTS_FILE, encoding="utf-8") as f:
    data_elements = json.load(f)["dataElements"]

data_element_map = {
    de["name"].strip(): de["id"]
    for de in data_elements
}

# ==============================
# Processar CSV
# ==============================

with open(INPUT_CSV, newline='', encoding="utf-8") as infile:
    reader = csv.DictReader(infile)

    new_fieldnames = []

    for field in reader.fieldnames:
        if field in ["orgUnit", "orgUnitName", "orgUnitCode", "trackedEntityInstance"]:
            new_fieldnames.append(field)
        else:
            de_id = data_element_map.get(field.strip())
            if de_id:
                new_fieldnames.append(de_id)
            else:
                print(f"⚠ DataElement não encontrado: {field}")
                new_fieldnames.append(field)

    rows = []

    for row in reader:
        new_row = {}
        for old_field, new_field in zip(reader.fieldnames, new_fieldnames):
            new_row[new_field] = row[old_field]
        rows.append(new_row)

with open(OUTPUT_CSV, "w", newline='', encoding="utf-8") as outfile:
    writer = csv.DictWriter(outfile, fieldnames=new_fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print("✔ data3_ready.csv gerado com sucesso.")