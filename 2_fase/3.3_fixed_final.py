import os
import json
import unicodedata
from datetime import date
from typing import Dict

# -------------------------------
# Funções auxiliares
# -------------------------------

def make_prefix(file_name: str) -> str:
    """Cria prefixo único por ficheiro (3 letras)."""
    base = os.path.splitext(os.path.basename(file_name))[0]
    base = ''.join(ch for ch in base if ch.isalpha())
    return base[:3].upper().ljust(3, "X")

def normalize_name(s: str) -> str:
    """Normaliza nomes para evitar duplicados."""
    if not s:
        return ""
    s = s.strip().lower()
    # Remove acentos
    s = ''.join(c for c in unicodedata.normalize("NFD", s)
                if unicodedata.category(c) != "Mn")
    # Tratar casos com "-SEDE" -> considera só antes do hífen
    if "-sede" in s:
        s = s.split("-sede")[0]
    return s

def generate_id(prefix: str, counters: Dict[str, int]) -> str:
    """Gera ID com exactamente 11 caracteres: prefix + número zero-padded."""
    if prefix not in counters:
        counters[prefix] = 0
    counters[prefix] += 1
    width = 11 - len(prefix)
    return f"{prefix}{counters[prefix]:0{width}d}"

# -------------------------------
# Construção das OrgUnits
# -------------------------------

def build_orgunits(data, prefix: str):
    org_units = []
    counters: Dict[str, int] = {}
    today = date.today().isoformat()

    # Dicionários para não repetir e manter hierarquia correta
    seen = {
        "posto": {},       # posto_norm -> id
        "localidade": {},  # (posto_id, localidade_norm) -> id
        "us": {},          # (localidade_id, us_norm) -> id
        "aldeia": {}       # (us_id, aldeia_norm) -> id
    }

    for row in data:
        posto = row.get("posto")
        localidade = row.get("localidade")
        unidade = row.get("unidadeSanitaria")
        aldeia = row.get("aldeia")

        if not posto or not localidade or not unidade or not aldeia:
            continue

        # ---- Posto ----
        posto_norm = normalize_name(posto)
        if posto_norm not in seen["posto"]:
            posto_id = generate_id(prefix, counters)
            seen["posto"][posto_norm] = posto_id
            org_units.append({
                "id": posto_id,
                "name": posto,
                "shortName": posto,
                "parent": None,
                "openingDate": today,
                "code": "",
                "level": 4
            })
        posto_id = seen["posto"][posto_norm]

        # ---- Localidade ----
        loc_norm = normalize_name(localidade)
        loc_key = (posto_id, loc_norm)   # chave composta para evitar duplicados globais
        if loc_key not in seen["localidade"]:
            loc_id = generate_id(prefix, counters)
            seen["localidade"][loc_key] = loc_id
            org_units.append({
                "id": loc_id,
                "name": localidade,
                "shortName": localidade,
                "parent": {"id": posto_id},
                "openingDate": today,
                "code": "",
                "level": 5
            })
        loc_id = seen["localidade"][loc_key]

        # ---- Unidade Sanitária ----
        us_norm = normalize_name(unidade)
        us_key = (loc_id, us_norm)
        if us_key not in seen["us"]:
            us_id = generate_id(prefix, counters)
            seen["us"][us_key] = us_id
            org_units.append({
                "id": us_id,
                "name": unidade,
                "shortName": unidade,
                "parent": {"id": loc_id},
                "openingDate": today,
                "code": "",
                "level": 6
            })
        us_id = seen["us"][us_key]

        # ---- Aldeia ----
        aldeia_norm = normalize_name(aldeia)
        aldeia_key = (us_id, aldeia_norm)
        if aldeia_key not in seen["aldeia"]:
            aldeia_id = generate_id(prefix, counters)
            seen["aldeia"][aldeia_key] = aldeia_id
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

# -------------------------------
# Main
# -------------------------------

if __name__ == "__main__":
    INPUT_DIR = "data"
    OUTPUT_DIR = "destiny"

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for file_name in os.listdir(INPUT_DIR):
        if file_name.endswith(".json") and file_name != "mapping.json":
            input_file = os.path.join(INPUT_DIR, file_name)
            base_name = file_name.replace(".json", "")
            output_file = os.path.join(OUTPUT_DIR, f"{base_name}_orgUnit.json")

            prefix = make_prefix(file_name)
            print(f"📂 Processando {input_file} (prefix={prefix}) -> {output_file}")

            with open(input_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            org_units = build_orgunits(data, prefix)

            with open(output_file, "w", encoding="utf-8") as f:
                json.dump({"organisationUnits": org_units}, f, ensure_ascii=False, indent=4)

            print(f"✅ OrgUnits salvos em {output_file} ({len(org_units)} unidades)")
