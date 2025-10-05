# import os
# import json
# import unicodedata
# import re
# from pathlib import Path
#
# DESTINY_DIR = Path("orgs")            # onde estão os ficheiros com a árvore
# US_DIR = Path("unidadeSanitaria")     # onde estão as unidades reais (com ID e code do DHIS2)
# OUTPUT_DIR = Path("clean_orgs")       # destino corrigido
#
# OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
#
#
# def normalize_text(s: str) -> str:
#     """Remove acentos e normaliza espaços."""
#     if s is None:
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
#     """Carrega todas as unidades sanitárias e indexa por (name_norm, parent_norm)."""
#     us_by_name_parent = {}
#     us_by_name_only = {}
#
#     for file in US_DIR.glob("*.json"):
#         try:
#             with open(file, encoding="utf-8") as f:
#                 data = json.load(f)
#         except Exception as e:
#             print(f"⚠️ Falha ao ler {file}: {e}")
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
#             short = u.get("shortName", name)
#             code = u.get("code", "")
#             uid = u.get("id", "")
#             parent = u.get("parent", {}).get("name") or u.get("parentName") or ""
#             name_norm = normalize_text(name)
#             parent_norm = normalize_text(parent)
#
#             key = (name_norm, parent_norm)
#             if name_norm:
#                 us_by_name_only[name_norm] = u
#             if name_norm and parent_norm:
#                 us_by_name_parent[key] = u
#
#     print(f"🔎 Carregadas {len(us_by_name_parent)} unidades com parent, {len(us_by_name_only)} só por nome.")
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
#         print(f"⚠️ {file_path.name} não tem lista de organisationUnits.")
#         return
#
#     old_to_new = {}
#     updated = 0
#     fallback = 0
#     not_found = []
#
#     # 🟢 Mapa auxiliar para encontrar o nome da localidade de cada id (parent)
#     id_to_name = {ou["id"]: ou.get("name", "") for ou in ous}
#
#     # 1️⃣ Atualiza level 6 (unidade sanitária)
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
#         # 🟢 1ª tentativa — nome + parent (mais seguro)
#         if (name_norm, parent_norm) in us_by_name_parent:
#             found = us_by_name_parent[(name_norm, parent_norm)]
#         # 🟢 2ª tentativa — só pelo nome (fallback)
#         elif name_norm in us_by_name_only:
#             found = us_by_name_only[name_norm]
#             fallback += 1
#
#         if found:
#             old_id = ou["id"]
#             new_id = found["id"]
#             if old_id != new_id:
#                 old_to_new[old_id] = new_id
#                 ou["id"] = new_id
#                 ou["name"] = found["name"]
#                 ou["shortName"] = found.get("shortName", found["name"])
#                 ou["code"] = found.get("code", "")
#                 updated += 1
#         else:
#             not_found.append(f"{name} ({parent_name})")
#
#     # 2️⃣ Corrige parents de todos os níveis
#     parents_updated = 0
#     for ou in ous:
#         parent = ou.get("parent")
#         if isinstance(parent, dict) and (pid := parent.get("id")) in old_to_new:
#             parent["id"] = old_to_new[pid]
#             parents_updated += 1
#
#     # 3️⃣ Salva resultado
#     out_file = OUTPUT_DIR / file_path.name
#     with open(out_file, "w", encoding="utf-8") as f:
#         json.dump({"organisationUnits": ous}, f, ensure_ascii=False, indent=4)
#
#     print(f"✅ {file_path.name}: atualizadas={updated}, parents={parents_updated}, fallback={fallback}")
#     if not_found:
#         print(f"   ⚠️ Não encontradas ({len(not_found)}): {not_found[:10]}{'...' if len(not_found) > 10 else ''}")
#
#
# if __name__ == "__main__":
#     us_by_name_parent, us_by_name_only = load_us_units()
#
#     processed = 0
#     for file in DESTINY_DIR.glob("*.json"):
#         process_destiny_file(file, us_by_name_parent, us_by_name_only)
#         processed += 1
#
#     print(f"\n🔚 Processados {processed} ficheiros → saída: {OUTPUT_DIR.resolve()}")


# import os
# import json
# import unicodedata
# import re
# from pathlib import Path
#
# DESTINY_DIR = Path("orgs")            # onde estão os ficheiros gerados
# US_DIR = Path("unidadeSanitaria")     # onde estão as unidades reais (oficiais do DHIS2)
# OUTPUT_DIR = Path("clean_orgs")       # destino corrigido
#
# OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
#
#
# def normalize_text(s: str) -> str:
#     """Remove acentos, normaliza espaços e maiúsculas."""
#     if s is None:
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
#     """Carrega todas as unidades sanitárias e indexa por (name_norm, parent_norm)."""
#     us_by_name_parent = {}
#     us_by_name_only = {}
#
#     for file in US_DIR.glob("*.json"):
#         try:
#             with open(file, encoding="utf-8") as f:
#                 data = json.load(f)
#         except Exception as e:
#             print(f"⚠️ Falha ao ler {file}: {e}")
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
#             parent = u.get("parent", {}).get("name") or u.get("parentName") or ""
#             name_norm = normalize_text(name)
#             parent_norm = normalize_text(parent)
#             key = (name_norm, parent_norm)
#
#             if name_norm and parent_norm:
#                 us_by_name_parent[key] = u
#             if name_norm:
#                 us_by_name_only[name_norm] = u
#
#     print(f"🔎 Carregadas {len(us_by_name_parent)} unidades com parent, {len(us_by_name_only)} só por nome.")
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
#         print(f"⚠️ {file_path.name} não tem lista de organisationUnits.")
#         return
#
#     old_to_new = {}
#     updated = 0
#     fallback = 0
#     not_found = []
#
#     # 🟢 Mapa auxiliar: id → nome (para resolver parents)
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
#         # 🟢 Tentativa principal — match nome + parent
#         if (name_norm, parent_norm) in us_by_name_parent:
#             found = us_by_name_parent[(name_norm, parent_norm)]
#         # 🟢 Fallback — só pelo nome (opcional)
#         elif name_norm in us_by_name_only:
#             found = us_by_name_only[name_norm]
#             fallback += 1
#
#         if found:
#             old_id = ou["id"]
#             new_id = found.get("id", "").strip()
#             if new_id and old_id != new_id:
#                 old_to_new[old_id] = new_id
#                 ou["id"] = new_id
#                 ou["name"] = found.get("name", ou["name"])
#                 ou["shortName"] = found.get("shortName", ou["shortName"])
#                 # 🟢 só copia o code se realmente existir no found
#                 if found.get("code"):
#                     ou["code"] = found["code"]
#                 updated += 1
#         else:
#             # 🟢 NÃO faz nenhuma alteração se não encontrou match
#             not_found.append(f"{name} ({parent_name})")
#
#     # 🟢 Segunda passagem — atualizar apenas parents que mudaram
#     parents_updated = 0
#     for ou in ous:
#         parent = ou.get("parent")
#         if isinstance(parent, dict):
#             pid = parent.get("id")
#             if pid in old_to_new:
#                 parent["id"] = old_to_new[pid]
#                 parents_updated += 1
#
#     out_file = OUTPUT_DIR / file_path.name
#     with open(out_file, "w", encoding="utf-8") as f:
#         json.dump({"organisationUnits": ous}, f, ensure_ascii=False, indent=4)
#
#     print(f"✅ {file_path.name}: atualizadas={updated}, parents={parents_updated}, fallback={fallback}")
#     if not_found:
#         print(f"   ⚠️ Não encontradas ({len(not_found)}): {not_found[:10]}{'...' if len(not_found) > 10 else ''}")
#
#
# if __name__ == "__main__":
#     us_by_name_parent, us_by_name_only = load_us_units()
#
#     processed = 0
#     for file in DESTINY_DIR.glob("*.json"):
#         process_destiny_file(file, us_by_name_parent, us_by_name_only)
#         processed += 1
#
#     print(f"\n🔚 Processados {processed} ficheiros → saída: {OUTPUT_DIR.resolve()}")



# import os
# import json
# import unicodedata
# import re
# from pathlib import Path
# 
# DESTINY_DIR = Path("orgs")            # onde estão os ficheiros de origem
# US_DIR = Path("unidadeSanitaria")     # onde estão as unidades do DHIS2
# OUTPUT_DIR = Path("clean_orgs")       # destino corrigido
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
#     """Carrega todas as unidades sanitárias e indexa por (nome, parent)."""
#     us_by_name_parent = {}
#     us_by_name_only = {}
# 
#     for file in US_DIR.glob("*.json"):
#         try:
#             with open(file, encoding="utf-8") as f:
#                 data = json.load(f)
#         except Exception as e:
#             print(f"⚠️ Falha ao ler {file}: {e}")
#             continue
# 
#         if isinstance(data, dict):
#             if "organisationUnits" in data:
#                 units = data["organisationUnits"]
#             else:
#                 # tenta encontrar listas dentro do dict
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
#     print(f"🔎 Carregadas {len(us_by_name_parent)} unidades com parent e {len(us_by_name_only)} só por nome.")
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
#         # 1️⃣ tentativa — nome + parent
#         if (name_norm, parent_norm) in us_by_name_parent:
#             found = us_by_name_parent[(name_norm, parent_norm)]
#         # 2️⃣ tentativa — só nome (fallback, controlado)
#         elif name_norm in us_by_name_only:
#             found = us_by_name_only[name_norm]
#             fallback_count += 1
# 
#         if found:
#             old_id = ou.get("id")
#             new_id = found.get("id", "").strip()
#             if new_id and old_id != new_id:
#                 # faz atualização apenas onde há correspondência confirmada
#                 old_to_new[old_id] = new_id
#                 ou["id"] = new_id
#                 ou["name"] = found.get("name", ou["name"])
#                 ou["shortName"] = found.get("shortName", ou["shortName"])
#                 # ⚠️ só copia o code se existir e não for vazio
#                 if found.get("code"):
#                     ou["code"] = found["code"]
#                 updated_count += 1
#         else:
#             # 🚫 Se não encontrar, não altera nada
#             not_found.append(f"{name} ({parent_name})")
#             continue
# 
#     # Atualiza parents com IDs novos
#     parent_updates = 0
#     for ou in ous:
#         parent = ou.get("parent")
#         if isinstance(parent, dict):
#             pid = parent.get("id")
#             if pid in old_to_new:
#                 parent["id"] = old_to_new[pid]
#                 parent_updates += 1
# 
#     # Salvar saída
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
# 
#     total = 0
#     for file in DESTINY_DIR.glob("*.json"):
#         process_destiny_file(file, us_by_name_parent, us_by_name_only)
#         total += 1
# 
#     print(f"\n🔚 Processados {total} ficheiros → saída: {OUTPUT_DIR.resolve()}")

import os
import json
import unicodedata
import re
from pathlib import Path

DESTINY_DIR = Path("orgs")
US_DIR = Path("unidadeSanitaria")
OUTPUT_DIR = Path("clean_orgs")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def normalize_text(s: str) -> str:
    """Remove acentos, normaliza espaços e maiúsculas para comparação robusta."""
    if not s:
        return ""
    s = str(s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.upper()
    s = re.sub(r"\s+", " ", s).strip()
    return s


def load_us_units():
    """Carrega unidades sanitárias e indexa por (nome, parent)."""
    us_by_name_parent = {}
    us_by_name_only = {}

    for file in US_DIR.glob("*.json"):
        try:
            with open(file, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"⚠️ Erro lendo {file}: {e}")
            continue

        if isinstance(data, dict):
            if "organisationUnits" in data:
                units = data["organisationUnits"]
            else:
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
            name = u.get("name", "")
            parent_name = u.get("parent", {}).get("name") or u.get("parentName") or ""
            name_norm = normalize_text(name)
            parent_norm = normalize_text(parent_name)

            key = (name_norm, parent_norm)
            if name_norm and parent_norm:
                us_by_name_parent[key] = u
            if name_norm:
                us_by_name_only[name_norm] = u

    print(f"🔎 Carregadas {len(us_by_name_parent)} unidades (com parent) e {len(us_by_name_only)} (só nome).")
    return us_by_name_parent, us_by_name_only


def process_destiny_file(file_path: Path, us_by_name_parent: dict, us_by_name_only: dict):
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

    old_to_new = {}
    updated_count = 0
    fallback_count = 0
    not_found = []

    # Mapa auxiliar: id → nome (para resolver o nome do parent)
    id_to_name = {ou["id"]: ou.get("name", "") for ou in ous}

    for ou in ous:
        if ou.get("level") != 6:
            continue

        name = ou.get("name", "")
        parent_id = ou.get("parent", {}).get("id", "")
        parent_name = id_to_name.get(parent_id, "")
        name_norm = normalize_text(name)
        parent_norm = normalize_text(parent_name)

        found = None

        # 1️⃣ Match nome + parent
        if (name_norm, parent_norm) in us_by_name_parent:
            found = us_by_name_parent[(name_norm, parent_norm)]
        # 2️⃣ Fallback só nome (controlado)
        elif name_norm in us_by_name_only:
            found = us_by_name_only[name_norm]
            fallback_count += 1

        if found:
            old_id = ou.get("id")
            new_id = found.get("id", "").strip()
            new_code = found.get("code", "").strip()

            if new_id:  # só se houver id válido
                old_to_new[old_id] = new_id
                ou["id"] = new_id
                ou["name"] = found.get("name", ou["name"])
                ou["shortName"] = found.get("shortName", ou["shortName"])
                if new_code:  # só substitui se code existir no US
                    ou["code"] = new_code
                updated_count += 1
        else:
            # mantém tudo intocado
            not_found.append(f"{name} ({parent_name})")

    # Atualiza parents (usando mapeamento)
    parent_updates = 0
    for ou in ous:
        parent = ou.get("parent")
        if isinstance(parent, dict):
            pid = parent.get("id")
            if pid in old_to_new:
                parent["id"] = old_to_new[pid]
                parent_updates += 1

    # Salvar JSON final
    out_file = OUTPUT_DIR / file_path.name
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump({"organisationUnits": ous}, f, ensure_ascii=False, indent=4)

    print(f"✅ {file_path.name}: atualizadas={updated_count}, parents={parent_updates}, fallback={fallback_count}")
    if not_found:
        print(f"   ⚠️ Não encontradas ({len(not_found)}): {not_found[:10]}{'...' if len(not_found) > 10 else ''}")


if __name__ == "__main__":
    us_by_name_parent, us_by_name_only = load_us_units()
    total = 0
    for file in DESTINY_DIR.glob("*.json"):
        process_destiny_file(file, us_by_name_parent, us_by_name_only)
        total += 1
    print(f"\n🔚 Processados {total} ficheiros → saída: {OUTPUT_DIR.resolve()}")
