import json
from datetime import date

# Contadores separados para cada nível
counters = {
    "posto": 0,
    "loc": 0,
    "us": 0,
    "aldeia": 0
}

def generate_id(prefix):
    counters[prefix] += 1
    return f"{prefix}{counters[prefix]:06d}"  # 6 dígitos, ajusta padding

def build_orgunits(data):
    org_units = []
    seen = { "posto": {}, "localidade": {}, "us": {}, "aldeia": {} }
    today = date.today().isoformat()

    for row in data:
        posto = row["posto"]
        localidade = row["localidade"]
        unidade = row["unidadeSanitaria"]
        aldeia = row["aldeia"]

        # Posto Administrativo (level 4)
        if posto not in seen["posto"]:
            posto_id = generate_id("posto")
            seen["posto"][posto] = posto_id
            org_units.append({
                "id": posto_id,
                "name": posto,
                "shortName": posto,
                "parent": None,
                "openingDate": today,
                "code": "",
                "level": 4
            })
        posto_id = seen["posto"][posto]

        # Localidade (level 5)
        if localidade not in seen["localidade"]:
            loc_id = generate_id("loc")
            seen["localidade"][localidade] = loc_id
            org_units.append({
                "id": loc_id,
                "name": localidade,
                "shortName": localidade,
                "parent": {"id": posto_id},
                "openingDate": today,
                "code": "",
                "level": 5
            })
        loc_id = seen["localidade"][localidade]

        # Unidade Sanitária (level 6)
        if unidade not in seen["us"]:
            us_id = generate_id("us")
            seen["us"][unidade] = us_id
            org_units.append({
                "id": us_id,
                "name": unidade,
                "shortName": unidade,
                "parent": {"id": loc_id},
                "openingDate": today,
                "code": "",
                "level": 6
            })
        us_id = seen["us"][unidade]

        # Aldeia (level 7)
        if aldeia not in seen["aldeia"]:
            aldeia_id = generate_id("aldeia")
            seen["aldeia"][aldeia] = aldeia_id
            org_units.append({
                "id": aldeia_id,
                "name": aldeia,
                "shortName": aldeia,
                "parent": {"id": us_id},
                "openingDate": today,
                "code": "",
                "level": 7
            })

    return org_units


if __name__ == "__main__":
    with open("../../data/rapale.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    org_units = build_orgunits(data)

    with open("../../destiny/orgUnits.json", "w", encoding="utf-8") as f:
        json.dump({"organisationUnits": org_units}, f, ensure_ascii=False, indent=4)

    print("✅ orgUnits com IDs sequenciais gerados em orgUnits.json")
