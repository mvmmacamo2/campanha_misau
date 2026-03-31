# import json
# import unicodedata
# import re
# from pathlib import Path
#
# DESTINY_DIR = Path("orgs")
# US_DIR = Path("unidadeSanitaria")
# OUTPUT_DIR = Path("clean_orgs")
#
# OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
#
#
# def normalize_text(s: str) -> str:
#     """Remove acentos, normaliza espaços e maiúsculas para comparação robusta."""
#     if not s:
#         return ""
#     s = str(s)
#     s = unicodedata.normalize("NFKD", s)
#     s = "".join(ch for ch in s if not unicodedata.combining(ch))
#     s = s.upper()
#     s = re.sub(r"\s+", " ", s).strip()
#     return s
#
#
# def load_us_units():
#     """Carrega unidades sanitárias e indexa por (nome, parent)."""
#     us_by_name_parent = {}
#     us_by_name_only = {}
#
#     for file in US_DIR.glob("*.json"):
#         try:
#             with open(file, encoding="utf-8") as f:
#                 data = json.load(f)
#         except Exception as e:
#             print(f"⚠️ Erro lendo {file}: {e}")
#             continue
#
#         if isinstance(data, dict):
#             if "organisationUnits" in data:
#                 units = data["organisationUnits"]
#             else:
#                 units = []
#                 for v in data.values():
#                     if isinstance(v, list):
#                         units = v
#                         break
#         elif isinstance(data, list):
#             units = data
#         else:
#             units = []
#
#         for u in units:
#             name = u.get("name", "")
#             parent_name = u.get("parent", {}).get("name") or u.get("parentName") or ""
#             name_norm = normalize_text(name)
#             parent_norm = normalize_text(parent_name)
#
#             key = (name_norm, parent_norm)
#             if name_norm and parent_norm:
#                 us_by_name_parent[key] = u
#             if name_norm:
#                 us_by_name_only[name_norm] = u
#
#     print(f"🔎 Carregadas {len(us_by_name_parent)} unidades (com parent) e {len(us_by_name_only)} (só nome).")
#     return us_by_name_parent, us_by_name_only
#
#
# def process_destiny_file(file_path: Path, us_by_name_parent: dict, us_by_name_only: dict):
#     try:
#         with open(file_path, encoding="utf-8") as f:
#             org_data = json.load(f)
#     except Exception as e:
#         print(f"⚠️ Erro lendo {file_path}: {e}")
#         return
#
#     ous = org_data.get("organisationUnits")
#     if not isinstance(ous, list):
#         print(f"⚠️ {file_path.name} não contém 'organisationUnits' válidos.")
#         return
#
#     old_to_new = {}
#     updated_count = 0
#     fallback_count = 0
#     not_found = []
#
#     # Mapa auxiliar: id → nome (para resolver o nome do parent)
#     id_to_name = {ou["id"]: ou.get("name", "") for ou in ous}
#
#     for ou in ous:
#         if ou.get("level") != 6:
#             continue
#
#         name = ou.get("name", "")
#         parent_id = ou.get("parent", {}).get("id", "")
#         parent_name = id_to_name.get(parent_id, "")
#         name_norm = normalize_text(name)
#         parent_norm = normalize_text(parent_name)
#
#         found = None
#
#         # 1️⃣ Match nome + parent
#         if (name_norm, parent_norm) in us_by_name_parent:
#             found = us_by_name_parent[(name_norm, parent_norm)]
#         # 2️⃣ Fallback só nome (controlado)
#         elif name_norm in us_by_name_only:
#             found = us_by_name_only[name_norm]
#             fallback_count += 1
#
#         if found:
#             old_id = ou.get("id")
#             new_id = found.get("id", "").strip()
#             new_code = found.get("code", "").strip()
#
#             if new_id:  # só se houver id válido
#                 old_to_new[old_id] = new_id
#                 ou["id"] = new_id
#                 ou["name"] = found.get("name", ou["name"])
#                 ou["shortName"] = found.get("shortName", ou["shortName"])
#                 if new_code:  # só substitui se code existir no US
#                     ou["code"] = new_code
#                 updated_count += 1
#         else:
#             # mantém tudo intocado
#             not_found.append(f"{name} ({parent_name})")
#
#     # Atualiza parents (usando mapeamento)
#     parent_updates = 0
#     for ou in ous:
#         parent = ou.get("parent")
#         if isinstance(parent, dict):
#             pid = parent.get("id")
#             if pid in old_to_new:
#                 parent["id"] = old_to_new[pid]
#                 parent_updates += 1
#
#     # Salvar JSON final
#     out_file = OUTPUT_DIR / file_path.name
#     with open(out_file, "w", encoding="utf-8") as f:
#         json.dump({"organisationUnits": ous}, f, ensure_ascii=False, indent=4)
#
#     print(f"✅ {file_path.name}: atualizadas={updated_count}, parents={parent_updates}, fallback={fallback_count}")
#     if not_found:
#         print(f"   ⚠️ Não encontradas ({len(not_found)}): {not_found[:10]}{'...' if len(not_found) > 10 else ''}")
#
#
# if __name__ == "__main__":
#     us_by_name_parent, us_by_name_only = load_us_units()
#     total = 0
#     for file in DESTINY_DIR.glob("*.json"):
#         process_destiny_file(file, us_by_name_parent, us_by_name_only)
#         total += 1
#     print(f"\n🔚 Processados {total} ficheiros → saída: {OUTPUT_DIR.resolve()}")


#
# import json
# import unicodedata
# import re
# from pathlib import Path
#
# DESTINY_DIR = Path("orgs")
# US_DIR = Path("unidadeSanitaria")
# OUTPUT_DIR = Path("clean_orgs")
#
# OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
#
#
# def normalize_text(s: str) -> str:
#     """Remove acentos, normaliza espaços e maiúsculas para comparação robusta."""
#     if not s:
#         return ""
#     s = str(s)
#     s = unicodedata.normalize("NFKD", s)
#     s = "".join(ch for ch in s if not unicodedata.combining(ch))
#     s = s.upper()
#     s = re.sub(r"[^A-Z0-9 ]+", " ", s)  # remove pontos e símbolos
#     s = re.sub(r"\s+", " ", s).strip()
#     return s
#
#
# def load_us_units():
#     """Carrega unidades sanitárias e indexa por (nome, distrito)."""
#     us_by_name_district = {}
#     us_by_name_only = {}
#
#     for file in US_DIR.glob("*.json"):
#         try:
#             with open(file, encoding="utf-8") as f:
#                 data = json.load(f)
#         except Exception as e:
#             print(f"⚠️ Erro lendo {file}: {e}")
#             continue
#
#         # Normaliza estrutura (lista ou dict)
#         if isinstance(data, dict):
#             if "organisationUnits" in data:
#                 units = data["organisationUnits"]
#             else:
#                 units = []
#                 for v in data.values():
#                     if isinstance(v, list):
#                         units = v
#                         break
#         elif isinstance(data, list):
#             units = data
#         else:
#             units = []
#
#         for u in units:
#             name = u.get("name", "")
#             parent_name = (
#                 u.get("parent", {}).get("name")
#                 or u.get("parentName")
#                 or ""
#             )
#
#             name_norm = normalize_text(name)
#             district_norm = normalize_text(parent_name)
#
#             if name_norm and district_norm:
#                 us_by_name_district[(name_norm, district_norm)] = u
#             if name_norm:
#                 us_by_name_only[name_norm] = u
#
#     print(f"🔎 Carregadas {len(us_by_name_district)} unidades (nome+distrito) e {len(us_by_name_only)} (só nome).")
#     return us_by_name_district, us_by_name_only
#
#
# def process_destiny_file(file_path: Path, us_by_name_district: dict, us_by_name_only: dict):
#     try:
#         with open(file_path, encoding="utf-8") as f:
#             org_data = json.load(f)
#     except Exception as e:
#         print(f"⚠️ Erro lendo {file_path}: {e}")
#         return
#
#     ous = org_data.get("organisationUnits")
#     if not isinstance(ous, list):
#         print(f"⚠️ {file_path.name} não contém 'organisationUnits' válidos.")
#         return
#
#     id_to_ou = {ou["id"]: ou for ou in ous}
#     id_to_name = {ou["id"]: ou.get("name", "") for ou in ous}
#
#     old_to_new = {}
#     updated_count = 0
#     fallback_count = 0
#     not_found = []
#
#     for ou in ous:
#         if ou.get("level") != 6:
#             continue
#
#         name = ou.get("name", "")
#         parent_id = ou.get("parent", {}).get("id", "")
#
#         # Obter o level 5 (pai imediato)
#         parent_ou = id_to_ou.get(parent_id)
#         parent_name = parent_ou.get("name", "") if parent_ou else ""
#
#         # Obter o level 4 (pai do pai)
#         district_name = ""
#         if parent_ou:
#             grand_parent_id = parent_ou.get("parent", {}).get("id", "")
#             district_ou = id_to_ou.get(grand_parent_id)
#             if district_ou:
#                 district_name = district_ou.get("name", "")
#
#         name_norm = normalize_text(name)
#         district_norm = normalize_text(district_name)
#
#         found = None
#
#         # 1️⃣ Match por nome + distrito (melhor correspondência)
#         if (name_norm, district_norm) in us_by_name_district:
#             found = us_by_name_district[(name_norm, district_norm)]
#         # 2️⃣ Fallback só por nome
#         elif name_norm in us_by_name_only:
#             found = us_by_name_only[name_norm]
#             fallback_count += 1
#
#         if found:
#             old_id = ou.get("id")
#             new_id = found.get("id", "").strip()
#             new_code = found.get("code", "").strip()
#
#             if new_id:
#                 old_to_new[old_id] = new_id
#                 ou["id"] = new_id
#                 ou["name"] = found.get("name", ou["name"])
#                 ou["shortName"] = found.get("shortName", ou["shortName"])
#                 if new_code:
#                     ou["code"] = new_code
#                 updated_count += 1
#         else:
#             not_found.append(f"{name} ({district_name})")
#
#     # Atualiza parents com novos IDs
#     parent_updates = 0
#     for ou in ous:
#         parent = ou.get("parent")
#         if isinstance(parent, dict):
#             pid = parent.get("id")
#             if pid in old_to_new:
#                 parent["id"] = old_to_new[pid]
#                 parent_updates += 1
#
#     # Salva resultado
#     out_file = OUTPUT_DIR / file_path.name
#     with open(out_file, "w", encoding="utf-8") as f:
#         json.dump({"organisationUnits": ous}, f, ensure_ascii=False, indent=4)
#
#     print(f"✅ {file_path.name}: atualizadas={updated_count}, pais={parent_updates}, fallback={fallback_count}")
#     if not_found:
#         print(f"   ⚠️ Não encontradas ({len(not_found)}): {not_found[:10]}{'...' if len(not_found) > 10 else ''}")
#
#
# if __name__ == "__main__":
#     us_by_name_district, us_by_name_only = load_us_units()
#     total = 0
#     for file in DESTINY_DIR.glob("*.json"):
#         process_destiny_file(file, us_by_name_district, us_by_name_only)
#         total += 1
#     print(f"\n🔚 Processados {total} ficheiros → saída: {OUTPUT_DIR.resolve()}")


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


def normalize_text(s: str) -> str:
    """Remove acentos, pontuação e normaliza texto para comparação robusta."""
    if not s:
        return ""
    s = str(s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.upper()
    s = re.sub(r"[^A-Z0-9 ]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def load_us_units():
    """Carrega unidades sanitárias e indexa por (nome, distrito)."""
    us_by_name_district = {}
    us_by_name_only = {}

    for file in US_DIR.glob("*.json"):
        try:
            with open(file, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"⚠️ Erro lendo {file}: {e}")
            continue

        # Extrair unidades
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
            parent_name = (
                u.get("parent", {}).get("name")
                or u.get("parentName")
                or ""
            )

            name_norm = normalize_text(name)
            district_norm = normalize_text(parent_name)

            if name_norm and district_norm:
                us_by_name_district[(name_norm, district_norm)] = u
            if name_norm:
                us_by_name_only[name_norm] = u

    print(f"🔎 Carregadas {len(us_by_name_district)} unidades (nome+distrito) e {len(us_by_name_only)} (só nome).")
    return us_by_name_district, us_by_name_only


def process_destiny_file(file_path: Path, us_by_name_district: dict, us_by_name_only: dict):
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

    # Mapas auxiliares
    id_to_ou = {ou["id"]: ou for ou in ous}
    id_to_name = {ou["id"]: ou.get("name", "") for ou in ous}

    old_to_new = {}
    updated_count = 0
    fallback_count = 0
    not_found_records = []

    for ou in ous:
        if ou.get("level") != 6:
            continue

        name = ou.get("name", "")
        parent_id = ou.get("parent", {}).get("id")

        # Obter o pai (level 5)
        parent_ou = id_to_ou.get(parent_id)
        parent_name = parent_ou.get("name", "") if parent_ou else ""

        # Obter o pai do pai (level 4)
        grand_parent_id = parent_ou.get("parent", {}).get("id") if parent_ou else None
        district_ou = id_to_ou.get(grand_parent_id)
        district_name = district_ou.get("name", "") if district_ou else ""

        name_norm = normalize_text(name)
        district_norm = normalize_text(district_name)

        found = None

        # 1️⃣ Match por nome + distrito
        if (name_norm, district_norm) in us_by_name_district:
            found = us_by_name_district[(name_norm, district_norm)]
        # 2️⃣ Fallback só nome
        elif name_norm in us_by_name_only:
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

    # Atualiza os parents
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


if __name__ == "__main__":
    us_by_name_district, us_by_name_only = load_us_units()
    total = 0
    for file in DESTINY_DIR.glob("*.json"):
        process_destiny_file(file, us_by_name_district, us_by_name_only)
        total += 1
    print(f"\n🔚 Processados {total} ficheiros → saída: {OUTPUT_DIR.resolve()}  |  não encontradas → {NOT_FOUND_DIR.resolve()}")

