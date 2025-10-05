import os
import json
from datetime import date
from typing import Dict

# Função para criar prefixo único por ficheiro
def make_prefix(file_name: str) -> str:
    base = os.path.splitext(os.path.basename(file_name))[0]
    # pega só letras, remove números e underscores
    base = ''.join(ch for ch in base if ch.isalpha())
    return base[:3].upper().ljust(3, "X")  # sempre 3 letras (preenche com X se menor)

def generate_id(prefix: str, counters: Dict[str, int]) -> str:
    """
    Gera um id com EXACTAMENTE 11 caracteres: prefix + zero-padded number.
    Prefix já é único por ficheiro.
    """
    if prefix not in counters:
        counters[prefix] = 0

    counters[prefix] += 1
    width = 11 - len(prefix)  # padding depende do prefixo
    return f"{prefix}{counters[prefix]:0{width}d}"

def build_orgunits(data, prefix: str):
    org_units = []
    counters: Dict[str, int] = {}
    seen = {"posto": {}, "localidade": {}, "us": {}, "aldeia": {}}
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
            posto_id = generate_id(prefix, counters)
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
            loc_id = generate_id(prefix, counters)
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
            us_id = generate_id(prefix, counters)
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
            aldeia_id = generate_id(prefix, counters)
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
    INPUT_DIR = "data"
    OUTPUT_DIR = "destiny"

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for file_name in os.listdir(INPUT_DIR):
        if file_name.endswith(".json") and file_name != "mapping.json":
            input_file = os.path.join(INPUT_DIR, file_name)
            base_name = file_name.replace(".json", "")
            output_file = os.path.join(OUTPUT_DIR, f"{base_name}_orgUnit.json")

            prefix = make_prefix(file_name)  # prefixo exclusivo por ficheiro
            print(f"📂 Processando {input_file} (prefix={prefix}) -> {output_file}")

            with open(input_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            org_units = build_orgunits(data, prefix)

            with open(output_file, "w", encoding="utf-8") as f:
                json.dump({"organisationUnits": org_units}, f, ensure_ascii=False, indent=4)

            print(f"✅ OrgUnits salvos em {output_file} ({len(org_units)} unidades)")
