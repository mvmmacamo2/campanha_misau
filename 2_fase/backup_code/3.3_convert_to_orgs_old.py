import os
import json
import re
import unicodedata
from datetime import date
from typing import Dict

TYPE_CODE = {
    "posto": "P",
    "localidade": "L",
    "us": "U",
    "aldeia": "A"
}

def make_file_prefix(name: str, length: int = 2) -> str:
    """
    Normaliza o nome do ficheiro e devolve um prefixo (por defeito 2 letras).
    Remove acentos e caracteres não alfanuméricos, converte para uppercase.
    Se o resultado for mais curto que `length`, completa com 'X'.
    """
    s = str(name)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^A-Za-z0-9]", "", s).upper()
    if len(s) < length:
        s = s.ljust(length, "X")
    return s[:length]

def generate_id_for_file(file_prefix: str, type_key: str, counters: Dict[str, int]) -> str:
    """
    Gera ID com EXACTAMENTE 11 caracteres: <file_prefix><type_code><counter_zero_padded>
    Ex.: ERP00000001 (file_prefix='ER', type_key='posto')
    """
    if type_key not in counters:
        raise ValueError(f"type_key inválido: {type_key}")

    counters[type_key] += 1
    type_code = TYPE_CODE[type_key]

    # comprimento restante para o número
    width = 11 - len(file_prefix) - 1  # 1 => letra do tipo
    if width <= 0:
        raise ValueError(f"Prefixo '{file_prefix}' demasiado longo para caber em 11 caracteres.")

    return f"{file_prefix}{type_code}{counters[type_key]:0{width}d}"

def build_orgunits(data, file_prefix: str, counters: Dict[str, int]):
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

        # Posto Administrativo (level 4)
        if posto not in seen["posto"]:
            posto_id = generate_id_for_file(file_prefix, "posto", counters)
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
            loc_id = generate_id_for_file(file_prefix, "localidade", counters)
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
            us_id = generate_id_for_file(file_prefix, "us", counters)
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
            aldeia_id = generate_id_for_file(file_prefix, "aldeia", counters)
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

    # podes alterar prefix_length para 2 ou 3 (3 reduz riscos de prefixos idênticos entre ficheiros)
    prefix_length = 2

    for file_name in os.listdir(INPUT_DIR):
        if file_name.endswith(".json") and file_name != "mapping.json":
            input_file = os.path.join(INPUT_DIR, file_name)
            base_name = file_name.replace(".json", "")
            file_prefix = make_file_prefix(base_name, length=prefix_length)

            # contadores locais por ficheiro (reiniciam a cada ficheiro)
            counters = { "posto": 0, "localidade": 0, "us": 0, "aldeia": 0 }

            output_file = os.path.join(OUTPUT_DIR, f"{base_name}_orgUnit.json")

            print(f"📂 Processando {input_file} -> {output_file} (prefixo {file_prefix})")
            with open(input_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            org_units = build_orgunits(data, file_prefix, counters)

            with open(output_file, "w", encoding="utf-8") as f:
                json.dump({"organisationUnits": org_units}, f, ensure_ascii=False, indent=4)

            print(f"✅ OrgUnits salvos em {output_file} ({len(org_units)} unidades)")