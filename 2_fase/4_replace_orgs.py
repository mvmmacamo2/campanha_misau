import json
import unicodedata
from pathlib import Path

DESTINY_DIR = Path("destiny")
MAP_FILE = Path("mapping/mapping.json")
OUTPUT_DIR = Path("orgs")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def normalize_name(s: str) -> str:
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

    mapping = {normalize_name(m["orgUnitName"]): m["orgUnitId"] for m in mapping_data}

    parent_id = None
    updated_count = 0
    not_found = []

    # Encontrar o primeiro parent correspondente
    for ou in org_data.get("organisationUnits", []):
        if ou.get("level") == 4:
            norm_name = normalize_name(ou.get("name", ""))
            if norm_name in mapping:
                parent_id = mapping[norm_name]
                break

    if parent_id:
        for ou in org_data.get("organisationUnits", []):
            if ou.get("level") == 4:
                ou["parent"] = {"id": parent_id}
                updated_count += 1
    else:
        not_found = [ou.get("name") for ou in org_data.get("organisationUnits", []) if ou.get("level") == 4]

    out_file.write_text(json.dumps(org_data, ensure_ascii=False, indent=4), encoding="utf-8")

    print(f"✅ {org_file.name} atualizado. {updated_count} orgUnits level=4 receberam o mesmo parent.")
    if not_found:
        print("⚠️ Sem correspondência:", not_found)


if __name__ == "__main__":
    for org_file in DESTINY_DIR.glob("*_orgUnit.json"):
        out_file = OUTPUT_DIR / org_file.name.replace("_orgUnit.json", "_orgUnit_updated.json")
        update_parents(org_file, MAP_FILE, out_file)
