import json
import uuid

def generate_id():
    return str(uuid.uuid4())[:8]  # id curto e único

def build_orgunits(data):
    org_units = []
    seen = {}  # para evitar repetição

    for row in data:
        posto = row["posto"]
        localidade = row["localidade"]
        unidade = row["unidadeSanitaria"]
        aldeia = row["aldeia"]

        # Posto
        if posto not in seen:
            posto_id = f"posto-{generate_id()}"
            seen[posto] = posto_id
            org_units.append({
                "id": posto_id,
                "name": posto,
                "shortName": posto,
                "parent": None,
                "openingDate": "1970-01-01",
                "code": ""
            })

        # Localidade
        if localidade not in seen:
            loc_id = f"loc-{generate_id()}"
            seen[localidade] = loc_id
            org_units.append({
                "id": loc_id,
                "name": localidade,
                "shortName": localidade,
                "parent": {"id": seen[posto]},
                "openingDate": "1970-01-01",
                "code": ""
            })

        # Unidade Sanitária
        if unidade not in seen:
            us_id = f"us-{generate_id()}"
            seen[unidade] = us_id
            org_units.append({
                "id": us_id,
                "name": unidade,
                "shortName": unidade,
                "parent": {"id": seen[localidade]},
                "openingDate": "1970-01-01",
                "code": ""
            })

        # Aldeia
        if aldeia not in seen:
            aldeia_id = f"ald-{generate_id()}"
            seen[aldeia] = aldeia_id
            org_units.append({
                "id": aldeia_id,
                "name": aldeia,
                "shortName": aldeia,
                "parent": {"id": seen[unidade]},
                "openingDate": "1970-01-01",
                "code": ""
            })

    return org_units


if __name__ == "__main__":
    with open("../../data/rapale.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    org_units = build_orgunits(data)

    with open("../../destiny/orgUnits.json", "w", encoding="utf-8") as f:
        json.dump({"organisationUnits": org_units}, f, ensure_ascii=False, indent=4)

    print("✅ orgUnits gerados em orgUnits.json")
