import os
import json
import unicodedata
import re
from pathlib import Path

# DESTINY_DIR = Path("destiny")
DESTINY_DIR = Path("orgs")
US_DIR = Path("unidadeSanitaria")
OUTPUT_DIR = Path("clean_orgs")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def normalize_text(s: str) -> str:
    """Remove acentos, normaliza espaços, maiúsculas — para comparação robusta."""
    if s is None:
        return ""
    s = str(s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.upper()
    s = re.sub(r"\s+", " ", s).strip()
    return s


def load_us_units():
    """
    Carrega todas as unidades sanitárias da pasta US_DIR.
    Retorna:
      - us_by_id: { id_stripped -> unit_dict }
      - us_by_name_norm: { normalize(name) -> unit_dict }  (fallback)
    """
    us_by_id = {}
    us_by_name_norm = {}

    for file in US_DIR.glob("*.json"):
        try:
            with open(file, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"⚠️ Não foi possível ler {file}: {e}")
            continue

        # extrai lista de unidades daquele ficheiro
        if isinstance(data, dict):
            if "organisationUnits" in data and isinstance(data["organisationUnits"], list):
                units = data["organisationUnits"]
            # alguns ficheiros já podem ser uma lista directamente dentro do json
            elif isinstance(data.get("units") or data.get("items"), list):
                units = data.get("units") or data.get("items")
            else:
                # Se for um dict com id e name -> tratamos como 1 unidade
                if "id" in data and "name" in data:
                    units = [data]
                else:
                    # tentamos encontrar listas nos valores
                    units = []
                    for v in data.values():
                        if isinstance(v, list):
                            units = v
                            break
        elif isinstance(data, list):
            units = data
        else:
            units = []

        for u in units:
            uid = str(u.get("id", "")).strip()
            name = u.get("name") or ""
            short = u.get("shortName") or name
            code = u.get("code", "") or ""

            if uid:
                us_by_id[uid.strip()] = {
                    "id": uid.strip(),
                    "name": name.strip(),
                    "shortName": short.strip(),
                    "code": code
                }

            # guarda por nome normalizado como fallback (p.ex. quando id não bate exactamente)
            name_norm = normalize_text(name)
            if name_norm:
                us_by_name_norm[name_norm] = {
                    "id": uid.strip(),
                    "name": name.strip(),
                    "shortName": short.strip(),
                    "code": code
                }

    print(f"🔎 Unidades sanitárias carregadas: {len(us_by_id)} por id, {len(us_by_name_norm)} por nome")
    return us_by_id, us_by_name_norm


def process_destiny_file(file_path: Path, us_by_id: dict, us_by_name_norm: dict):
    try:
        with open(file_path, encoding="utf-8") as f:
            org_data = json.load(f)
    except Exception as e:
        print(f"⚠️ Erro lendo {file_path}: {e}")
        return

    ous = org_data.get("organisationUnits")
    if not isinstance(ous, list):
        print(f"⚠️ {file_path.name} não tem 'organisationUnits' como lista — pulando.")
        return

    # mapeamento old->new para actualizar parents
    old_to_new = {}
    updated_count = 0
    fallback_matches = 0
    not_found = []

    # 1) primeiro pass — actualiza level 6
    for ou in ous:
        if ou.get("level") == 6:
            name_field = str(ou.get("name", "")).strip()
            name_norm = normalize_text(name_field)

            found = None

            # tentativa 1: match directo por id (muito comum: name_field contem o id)
            if name_field in us_by_id:
                found = us_by_id[name_field]
            # tentativa 2: match id case-insensitive
            else:
                for uid in us_by_id.keys():
                    if uid.upper() == name_field.upper():
                        found = us_by_id[uid]
                        break
            # tentativa 3: match por name normalizado (fallback)
            if not found and name_norm in us_by_name_norm:
                found = us_by_name_norm[name_norm]
                fallback_matches += 1

            if found:
                old_id = ou.get("id")
                new_id = found["id"]
                if old_id != new_id:
                    old_to_new[old_id] = new_id
                    # substitui campos conforme pedido
                    ou["id"] = new_id
                    ou["name"] = found["name"]
                    ou["shortName"] = found["shortName"]
                    ou["code"] = found.get("code", "") or ""
                    ou["level"] = 6  # mantém level 6 explicitamente
                    updated_count += 1
            else:
                not_found.append(name_field)

    # 2) segunda pass — actualizar parents que apontem para old_level6 ids
    parent_updates = 0
    for ou in ous:
        parent = ou.get("parent")
        if isinstance(parent, dict):
            pid = parent.get("id")
            if pid in old_to_new:
                parent["id"] = old_to_new[pid]
                parent_updates += 1

    # 3) grava resultado em OUTPUT_DIR
    out_file = OUTPUT_DIR / file_path.name
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump({"organisationUnits": ous}, f, ensure_ascii=False, indent=4)

    print(f"✅ {file_path.name}: level6 atualizados={updated_count}, parents actualizados={parent_updates}, fallback_by_name={fallback_matches}")
    if not_found:
        print(f"   ⚠️ Não encontrados (level6 name): {not_found[:10]}{'...' if len(not_found)>10 else ''}")


if __name__ == "__main__":
    us_by_id, us_by_name_norm = load_us_units()

    processed = 0
    for dest_file in DESTINY_DIR.glob("*.json"):
        process_destiny_file(dest_file, us_by_id, us_by_name_norm)
        processed += 1

    print(f"\n🔚 Processados {processed} ficheiros. Saída em: {OUTPUT_DIR.resolve()}")
