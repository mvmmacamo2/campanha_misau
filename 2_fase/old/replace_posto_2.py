import json
import unicodedata
from pathlib import Path

# ORG_FILE = Path("/mnt/data/orgUnits.json")
# MAP_FILE = Path("/mnt/data/mapping.json")
# OUT_FILE = Path("/mnt/data/orgUnits_updated.json")

# ORG_FILE = Path("destiny/orgUnits.json")
ORG_FILE = Path("destiny/erati_orgUnit.json")
MAP_FILE = Path("../../data/old/mapping.json")
OUT_FILE = Path("../../orgs/orgUnits_updated.json")

def normalize_name(s: str) -> str:
    """Normaliza nomes para comparação:
       - remove acentos
       - pega apenas texto antes de '-'
       - passa para maiúsculas
       - remove espaços extras
    """
    if s is None:
        return ""
    s = str(s)
    # remover acentos
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    # se houver '-', usa apenas o que vem antes
    if "-" in s:
        s = s.split("-", 1)[0]
    s = s.upper().strip()
    # normalizar espaços
    s = " ".join(s.split())
    return s

def update_parents(org_file, map_file, out_file):
    # Carrega dados
    org_data = json.loads(Path(org_file).read_text(encoding="utf-8"))
    mapping_data = json.loads(Path(map_file).read_text(encoding="utf-8"))

    # Criar dicionário {nome_normalizado: orgUnitId}
    mapping = {normalize_name(m["orgUnitName"]): m["orgUnitId"] for m in mapping_data}

    updated = 0
    not_found = []

    for ou in org_data.get("organisationUnits", []):
        if ou.get("level") == 4:  # só nível 4 (postos)
            norm_name = normalize_name(ou.get("name", ""))
            if norm_name in mapping:
                ou["parent"] = {"id": mapping[norm_name]}
                updated += 1
            else:
                not_found.append(ou.get("name"))

    # Salvar resultado
    Path(out_file).write_text(json.dumps(org_data, ensure_ascii=False, indent=4), encoding="utf-8")

    print(f"✅ Atualização concluída. {updated} orgUnits level=4 tiveram parent atualizado.")
    if not_found:
        print("⚠️ Sem correspondência:", not_found)

if __name__ == "__main__":
    update_parents(ORG_FILE, MAP_FILE, OUT_FILE)
