import json
import unicodedata
from pathlib import Path

# ORG_FILE = Path("destiny/orgUnits.json")
ORG_FILE = Path("destiny/erati_orgUnit.json")
MAP_FILE = Path("../../data/old/mapping.json")
OUT_FILE = Path("../../orgs/orgUnits_updated.json")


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


def update_parents(org_file, map_file, out_file):
    org_data = json.loads(Path(org_file).read_text(encoding="utf-8"))
    mapping_data = json.loads(Path(map_file).read_text(encoding="utf-8"))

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

    Path(out_file).write_text(json.dumps(org_data, ensure_ascii=False, indent=4), encoding="utf-8")

    print(f"✅ Atualização concluída. {updated_count} orgUnits level=4 receberam o mesmo parent.")
    if not_found:
        print("⚠️ Sem correspondência:", not_found)


if __name__ == "__main__":
    update_parents(ORG_FILE, MAP_FILE, OUT_FILE)
