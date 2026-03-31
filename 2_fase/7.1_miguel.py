import json
import unicodedata
import re
from pathlib import Path

DESTINY_DIR = Path("orgs")
US_DIR = Path("unidadeSanitaria")
OUTPUT_DIR = Path("clean_orgs")
NOT_FOUND_DIR = Path("not_found")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
NOT_FOUND_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------
# Normalização de texto e comparação inteligente
# --------------------------------------------
def normalize_text(s: str) -> str:
    """Remove acentos, pontuação e normaliza texto para comparação robusta."""
    if not s:
        return ""
    s = str(s)
    s = s.upper().replace("C.S.", "CS").replace("C.S", "CS").replace(".", "")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^A-Z0-9 ]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


# --------------------------------------------
# Carregar unidades sanitárias (referência)
# --------------------------------------------
def load_us_units():
    """Carrega unidades sanitárias e indexa por (nome normalizado, id_parent)."""
    us_by_name_parentid = {}
    us_by_name_only = {}

    for file in US_DIR.glob("*.json"):
        try:
            with open(file, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"⚠️ Erro lendo {file}: {e}")
            continue

        if isinstance(data, dict):
            units = data.get("organisationUnits") or next(
                (v for v in data.values() if isinstance(v, list)), []
            )
        elif isinstance(data, list):
            units = data
        else:
            units = []

        for u in units:
            name = u.get("name", "")
            parent_id = u.get("parent", {}).get("id", "")

            name_norm = normalize_text(name)
            if name_norm and parent_id:
                us_by_name_parentid[(name_norm, parent_id)] = u
            if name_norm:
                us_by_name_only[name_norm] = u

    print(f"🔎 Carregadas {len(us_by_name_parentid)} unidades (nome+parent_id) e {len(us_by_name_only)} (só nome).")
    return us_by_name_parentid, us_by_name_only


# --------------------------------------------
# Processar um ficheiro de destino (orgUnits)
# --------------------------------------------
def process_destiny_file(file_path: Path, us_by_name_parentid: dict, us_by_name_only: dict):
    try:
        with open(file_path, encoding="utf-8") as f:
            org_data = json.load(f)
    except Exception as e:
        print(f"⚠️ Erro lendo {file_path}: {e}")
        return

    ous = org_data.get("organisationUnits")
    if not isinstance(ous, list):
        print(f"⚠️ {file_path.name} não contém 'organisationUnits' válidos.")
        return

    id_to_ou = {ou["id"]: ou for ou in ous}
    old_to_new = {}
    updated_count = 0
    fallback_count = 0
    not_found_records = []

    for ou in ous:
        if ou.get("level") != 6:
            continue

        name = ou.get("name", "")
        parent_id = ou.get("parent", {}).get("id")

        # Obter parent (nível 5)
        parent_ou = id_to_ou.get(parent_id)
        parent_name = parent_ou.get("name", "") if parent_ou else ""

        # Obter o parent do parent (nível 4 — distrito)
        grand_parent_id = parent_ou.get("parent", {}).get("id") if parent_ou else None
        district_ou = id_to_ou.get(grand_parent_id)
        district_name = district_ou.get("name", "") if district_ou else ""

        # Normalização
        name_norm = normalize_text(name)
        district_norm = normalize_text(district_name)
        district_id = district_ou["id"] if district_ou else ""

        found = None

        # 1️⃣ Match por (nome normalizado + ID do distrito)
        if (name_norm, district_id) in us_by_name_parentid:
            found = us_by_name_parentid[(name_norm, district_id)]
        else:
            # 2️⃣ Match por nome + distrito aproximado (normalizado)
            for (n_key, p_id), unit in us_by_name_parentid.items():
                if n_key == name_norm:
                    parent_name_us = normalize_text(unit.get("parent", {}).get("name", ""))
                    if district_norm == parent_name_us or district_norm in parent_name_us or parent_name_us in district_norm:
                        found = unit
                        break

        # 3️⃣ Fallback só nome
        if not found and name_norm in us_by_name_only:
            found = us_by_name_only[name_norm]
            fallback_count += 1

        if found:
            old_id = ou["id"]
            new_id = found.get("id", "").strip()
            new_code = found.get("code", "").strip()

            if new_id:
                old_to_new[old_id] = new_id
                ou["id"] = new_id
                ou["name"] = found.get("name", ou["name"])
                ou["shortName"] = found.get("shortName", ou["shortName"])
                if new_code:
                    ou["code"] = new_code
                updated_count += 1
        else:
            not_found_records.append({
                "id": ou.get("id"),
                "name": name,
                "level": ou.get("level"),
                "parent": parent_name,
                "district": district_name
            })

    # Atualizar parents
    parent_updates = 0
    for ou in ous:
        parent = ou.get("parent")
        if isinstance(parent, dict):
            pid = parent.get("id")
            if pid in old_to_new:
                parent["id"] = old_to_new[pid]
                parent_updates += 1

    # Salvar ficheiro atualizado
    out_file = OUTPUT_DIR / file_path.name
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump({"organisationUnits": ous}, f, ensure_ascii=False, indent=4)

    # Salvar ficheiro dos não encontrados
    if not_found_records:
        nf_file = NOT_FOUND_DIR / file_path.name
        with open(nf_file, "w", encoding="utf-8") as f:
            json.dump({"notFound": not_found_records}, f, ensure_ascii=False, indent=4)

    print(f"✅ {file_path.name}: atualizadas={updated_count}, pais={parent_updates}, fallback={fallback_count}, não encontradas={len(not_found_records)}")


# --------------------------------------------
# Execução principal
# --------------------------------------------
if __name__ == "__main__":
    us_by_name_parentid, us_by_name_only = load_us_units()
    total = 0
    for file in DESTINY_DIR.glob("*.json"):
        process_destiny_file(file, us_by_name_parentid, us_by_name_only)
        total += 1
    print(f"\n🔚 Processados {total} ficheiros → saída: {OUTPUT_DIR.resolve()}  |  não encontradas → {NOT_FOUND_DIR.resolve()}")
