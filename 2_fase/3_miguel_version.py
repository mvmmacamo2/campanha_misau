import os
import json
import re
import unicodedata
from datetime import date
from typing import Dict

INPUT_DIR = "data"  # podes apontar para "/mnt/data" se necessário
OUTPUT_DIR = "destiny"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def normalize_text(s: str) -> str:
    if s is None:
        return ""
    s = str(s).strip()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return s

def canonical_base(s: str) -> str:
    """Canonical usado para agrupar 'posto' - remove 'sede' e punctuation, lowercase"""
    s = normalize_text(s).lower()
    s = re.sub(r'[-–_:]+', ' ', s)
    s = re.sub(r'\bsede\b', '', s)
    s = re.sub(r'[^a-z0-9\s]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def canonical_full(s: str) -> str:
    """Canonical mais permissivo (mantém 'sede' se existir) - usado para deduplicar nomes dentro de um mesmo nível"""
    s = normalize_text(s).lower()
    s = re.sub(r'[-–_:]+', ' ', s)
    s = re.sub(r'[^a-z0-9\s]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def display_base(s: str) -> str:
    """Nome a mostrar para o posto: remove o sufixo 'Sede' se existir, mas mantém capitalização básica"""
    s = normalize_text(s)
    s2 = re.sub(r'(?i)[\s\-–_:]*sede\b', '', s).strip()
    if s2:
        s = s2
    if s.isupper():
        return s
    return s.title()

def generate_id(prefix: str, counters: Dict[str,int]) -> str:
    if prefix not in counters:
        counters[prefix] = 0
    counters[prefix] += 1
    width = 11 - len(prefix)
    return f"{prefix}{counters[prefix]:0{width}d}"

def get_field(row: dict, keys):
    for k in keys:
        if k in row and row[k] not in (None, "", " "):
            return row[k]
    return ""

def build_orgunits(data, prefix: str):
    org_units = []
    counters: Dict[str, int] = {}
    postos = {}   # posto_key -> {id, name_display}
    localidades = {}  # posto_key -> local_key -> {id, name_display}
    unidades = {}  # (posto_key, local_key) -> us_key -> {id, name_display}
    aldeias = {}   # (posto_key, local_key, us_key) -> aldeia_key set
    today = date.today().isoformat()

    for row in data:
        raw_posto = get_field(row, ["posto", "Posto", "post", "PostoAdministrativo"])
        raw_local = get_field(row, ["localidade", "Localidade", "locality"])
        raw_us_id = get_field(row, ["unidadeSanitaria", "undadeSanitaria", "unidade_sanitaria"])
        raw_us_name = get_field(row, ["unidadeSanitariaName", "unidadeSanitaria_name", "unidadeSanitariaNome"])
        raw_aldeia = get_field(row, ["aldeia", "Aldeia", "aldeiaName"])

        if not raw_posto or not raw_local or not raw_us_name or not raw_aldeia:
            continue

        posto_key = canonical_base(raw_posto)
        local_key = canonical_full(raw_local)
        us_key = canonical_full(raw_us_name)
        aldeia_key = canonical_full(raw_aldeia)

        # Posto (nível 4) — usa canonical_base para agrupar e display_base para nome legível
        if posto_key not in postos:
            posto_id = generate_id(prefix, counters)
            postos[posto_key] = {"id": posto_id, "name": display_base(raw_posto)}
            org_units.append({
                "id": posto_id,
                "name": postos[posto_key]["name"],
                "shortName": postos[posto_key]["name"],
                "parent": None,
                "openingDate": today,
                "code": "",
                "level": 4
            })
        posto_id = postos[posto_key]["id"]

        # Localidade (nível 5) — deduplicar dentro do posto
        localidades.setdefault(posto_key, {})
        if local_key not in localidades[posto_key]:
            loc_id = generate_id(prefix, counters)
            localidades[posto_key][local_key] = {"id": loc_id, "name": raw_local}
            org_units.append({
                "id": loc_id,
                "name": raw_local,
                "shortName": raw_local,
                "parent": {"id": posto_id},
                "openingDate": today,
                "code": "",
                "level": 5
            })
        loc_id = localidades[posto_key][local_key]["id"]

        # Unidade sanitária (nível 6) — deduplicar dentro da localidade
        us_parent_key = (posto_key, local_key)
        unidades.setdefault(us_parent_key, {})
        if us_key not in unidades[us_parent_key]:
            us_id = generate_id(prefix, counters)
            us_name = raw_us_name or raw_us_id or us_key
            unidades[us_parent_key][us_key] = {"id": us_id, "name": us_name}
            org_units.append({
                "id": us_id,
                "name": us_name,
                "shortName": us_name,
                "parent": {"id": loc_id},
                "openingDate": today,
                # "code": raw_us_id or "",
                "code": "",
                "level": 6
            })
        us_id = unidades[us_parent_key][us_key]["id"]

        # Aldeia (nível 7) — deduplicar dentro da unidade
        aldeia_parent_key = (posto_key, local_key, us_key)
        aldeias.setdefault(aldeia_parent_key, set())
        if aldeia_key not in aldeias[aldeia_parent_key]:
            aldeia_id = generate_id(prefix, counters)
            aldeias[aldeia_parent_key].add(aldeia_key)
            org_units.append({
                "id": aldeia_id,
                "name": raw_aldeia,
                "shortName": raw_aldeia,
                "parent": {"id": us_id},
                "openingDate": today,
                "code": "",
                "level": 7
            })

    return org_units


if __name__ == "__main__":
    INPUT_DIR = "data"   # altera para "/mnt/data" no teu ambiente se preferires
    OUTPUT_DIR = "destiny"
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for file_name in os.listdir(INPUT_DIR):
        if file_name.endswith(".json") and file_name != "mapping.json":
            input_file = os.path.join(INPUT_DIR, file_name)
            base_name = file_name.replace(".json", "")
            output_file = os.path.join(OUTPUT_DIR, f"{base_name}_orgUnit.json")

            prefix = ''.join(ch for ch in os.path.splitext(os.path.basename(file_name))[0] if ch.isalpha())[:3].upper().ljust(3, "X")
            print(f"Processando {input_file} (prefix={prefix}) -> {output_file}")

            with open(input_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            org_units = build_orgunits(data, prefix)

            with open(output_file, "w", encoding="utf-8") as f:
                json.dump({"organisationUnits": org_units}, f, ensure_ascii=False, indent=2)

            print(f"Salvo: {output_file} ({len(org_units)} unidades)")
