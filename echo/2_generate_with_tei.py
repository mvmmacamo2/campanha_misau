import csv
import requests

# ==============================
# CONFIGURAÇÕES
# ==============================

DHIS2_URL = "https://dhis2.echomoz.org"
USERNAME = "sd"
PASSWORD = "sd4Ever!"

PROGRAM_ID = "Per7eJsB7En"

INPUT_CSV = "data3_mapped.csv"
OUTPUT_CSV = "data3_with_tei.csv"

# ==============================
# SESSION
# ==============================

session = requests.Session()
session.auth = (USERNAME, PASSWORD)

# ==============================
# CACHE DE TEIs
# ==============================

tei_cache = {}

def get_tei_by_orgunit(org_unit_id):
    if org_unit_id in tei_cache:
        return tei_cache[org_unit_id]

    url = f"{DHIS2_URL}/api/trackedEntityInstances"
    params = {
        "ou": org_unit_id,
        "program": PROGRAM_ID,
        "fields": "trackedEntityInstance,enrollments[enrollment,status,enrollmentDate,events[status,eventDate]]",
        "paging": "false"
    }

    r = session.get(url, params=params)
    if r.status_code != 200:
        tei_cache[org_unit_id] = None
        return None

    tei_list = r.json().get("trackedEntityInstances", [])
    if not tei_list:
        tei_cache[org_unit_id] = None
        return None

    # 🔥 Prioridade: TEI com enrollment ACTIVE e eventos pendentes (ou repetíveis)
    for tei in tei_list:
        for enr in tei.get("enrollments", []):
            if enr.get("status") == "ACTIVE":
                # Se tiver eventos, pegar o último
                events = enr.get("events", [])
                if events:
                    last_event = sorted(events, key=lambda e: e["eventDate"], reverse=True)[0]
                    tei_cache[org_unit_id] = tei["trackedEntityInstance"]
                    return tei["trackedEntityInstance"]
                else:
                    # Nenhum evento → TEI ativo disponível
                    tei_cache[org_unit_id] = tei["trackedEntityInstance"]
                    return tei["trackedEntityInstance"]

    # Se nenhum TEI ativo → pegar o mais recente enrollment
    sorted_teis = sorted(
        tei_list,
        key=lambda x: x["enrollments"][0]["enrollmentDate"]
        if x.get("enrollments") else "1900-01-01",
        reverse=True
    )
    selected = sorted_teis[0]["trackedEntityInstance"]
    tei_cache[org_unit_id] = selected
    return selected

def get_tei_by_orgunit_old(org_unit_id):
    # Se já buscámos antes, usar cache
    if org_unit_id in tei_cache:
        return tei_cache[org_unit_id]

    url = f"{DHIS2_URL}/api/trackedEntityInstances"
    params = {
        "ou": org_unit_id,
        "program": PROGRAM_ID,
        "fields": "trackedEntityInstance",
        "paging": "false"
    }

    response = session.get(url, params=params)

    if response.status_code != 200:
        print(f"❌ Erro ao buscar TEI para {org_unit_id}")
        tei_cache[org_unit_id] = None
        return None

    tei_list = response.json().get("trackedEntityInstances", [])

    if tei_list:
        tei_id = tei_list[0]["trackedEntityInstance"]
        tei_cache[org_unit_id] = tei_id
        return tei_id

    tei_cache[org_unit_id] = None
    return None

# ==============================
# PROCESSAR CSV
# ==============================

with open(INPUT_CSV, newline='', encoding="utf-8") as infile, \
     open(OUTPUT_CSV, "w", newline='', encoding="utf-8") as outfile:

    reader = csv.DictReader(infile)

    fieldnames = reader.fieldnames + ["trackedEntityInstance"]
    writer = csv.DictWriter(outfile, fieldnames=fieldnames)

    writer.writeheader()

    not_found = 0

    for row in reader:
        org_unit_id = row.get("orgUnit")

        if not org_unit_id:
            print("❌ orgUnit vazio")
            row["trackedEntityInstance"] = ""
            writer.writerow(row)
            continue

        tei_id = get_tei_by_orgunit(org_unit_id)

        if not tei_id:
            print(f"⚠ Nenhum TEI encontrado para {org_unit_id}")
            not_found += 1
            row["trackedEntityInstance"] = ""
        else:
            row["trackedEntityInstance"] = tei_id

        writer.writerow(row)

print("✔ Processo concluído.")
print(f"⚠ OrgUnits sem TEI: {not_found}")
print(f"✔ Cache utilizada para {len(tei_cache)} orgUnits únicas.")