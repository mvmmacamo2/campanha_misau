import os
import json
from datetime import date
from typing import Dict

# Contadores separados para cada prefixo
counters: Dict[str, int] = {
    "posto": 0,
    "loc": 0,
    "us": 0,
    "aldeia": 0
}

def generate_id(prefix: str) -> str:
    """
    Gera um id com EXACTAMENTE 11 caracteres: prefix + zero-padded number.
    Prefix deve ser um dos: 'posto', 'loc', 'us', 'aldeia'.
    """
    if prefix not in counters:
        raise ValueError(f"Prefixo inválido: {prefix}")

    width = 11 - len(prefix)
    if width <= 0:
        raise ValueError(f"Prefixo '{prefix}' muito longo para caber em 11 caracteres.")

    counters[prefix] += 1
    max_val = 10**width - 1
    if counters[prefix] > max_val:
        raise ValueError(f"Overflow do contador para prefixo '{prefix}'. Máx = {max_val}")

    return f"{prefix}{counters[prefix]:0{width}d}"

def build_orgunits(data):
    org_units = []
    seen = { "posto": {}, "localidade": {}, "us": {}, "aldeia": {} }
    today = date.today().isoformat()

    for row in data:
        posto = row.get("posto")
        localidade = row.get("localidade")
        unidade = row.get("unidadeSanitaria")
        aldeia = row.get("aldeia")

        if not posto or not localidade or not unidade or not aldeia:
            continue

        # Posto Administrativo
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

        # Localidade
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

        # Unidade Sanitária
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

        # Aldeia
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
    INPUT_DIR = "../data"
    OUTPUT_DIR = "../destiny"

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for file_name in os.listdir(INPUT_DIR):
        if file_name.endswith(".json") and file_name != "mapping.json":
            input_file = os.path.join(INPUT_DIR, file_name)
            base_name = file_name.replace(".json", "")
            output_file = os.path.join(OUTPUT_DIR, f"{base_name}_orgUnit.json")

            print(f"📂 Processando {input_file} -> {output_file}")
            with open(input_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            # zera os contadores para cada ficheiro (ids independentes por distrito)
            for k in counters.keys():
                counters[k] = 0

            org_units = build_orgunits(data)

            with open(output_file, "w", encoding="utf-8") as f:
                json.dump({"organisationUnits": org_units}, f, ensure_ascii=False, indent=4)

            print(f"✅ OrgUnits salvos em {output_file} ({len(org_units)} unidades)")
