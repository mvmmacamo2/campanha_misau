import json
import unicodedata
from pathlib import Path

DESTINY_DIR = Path("destiny")
# MAP_FILE = Path("data/mapping.json")
MAP_FILE = Path("mapping/mapping.json")
OUTPUT_DIR = Path("orgs")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def normalize_name(s: str) -> str:
    """Normaliza nomes para comparação: sem acentos, ignora -SEDE, uppercase."""
    if s is None:
        return ""
    s = str(s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    if "-" in s:
        s = s.split("-", 1)[0]
    s = s.upper().strip()
    s = " ".join(s.split())
    return s


def update_parents(org_file: Path, map_file: Path, out_file: Path):
    org_data = json.loads(org_file.read_text(encoding="utf-8"))
    mapping_data = json.loads(map_file.read_text(encoding="utf-8"))

    # cria dicionário {nome_normalizado: id}
    mapping = {normalize_name(m["orgUnitName"]): m["orgUnitId"] for m in mapping_data}

    # pega o nome do arquivo para achar parentId
    base_name = org_file.stem.replace("_orgUnit", "")
    norm_base = normalize_name(base_name)

    parent_id = mapping.get(norm_base)
    if not parent_id:
        print(f"⚠️ Não encontrei parent para {org_file.name} (nome={norm_base})")
        return

    updated_count = 0
    for ou in org_data.get("organisationUnits", []):
        if ou.get("level") == 4:
            ou["parent"] = {"id": parent_id}
            updated_count += 1

    out_file.write_text(json.dumps(org_data, ensure_ascii=False, indent=4), encoding="utf-8")
    print(f"✅ {org_file.name}: {updated_count} orgUnits level=4 receberam parent={parent_id}")


if __name__ == "__main__":
    for org_file in DESTINY_DIR.glob("*_orgUnit.json"):
        out_file = OUTPUT_DIR / org_file.name.replace("_orgUnit.json", "_orgUnit_updated.json")
        update_parents(org_file, MAP_FILE, out_file)
