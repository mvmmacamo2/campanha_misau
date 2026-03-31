import json
import unicodedata
from pathlib import Path

UPDATED_DIR = Path("../orgs")
US_FILE = Path("../../data/old/unidadeSanitaria.json")
OUTPUT_DIR = Path("../orgs_fixed")
UNMAPPED_FILE = Path("backup_orgs/unidades_nao_mapeadas.json")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def normalize_name(s: str) -> str:
    """Remove acentos, espaços extras, tabs e normaliza maiúsculas."""
    if s is None:
        return ""
    s = str(s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.replace("\t", " ")
    s = s.upper().strip()
    s = " ".join(s.split())
    return s


def build_us_mapping(us_file: Path) -> dict:
    """Constrói dict {nome_normalizado: id} a partir de unidadeSanitaria.json"""
    data = json.loads(us_file.read_text(encoding="utf-8"))
    return {normalize_name(u["name"]): u["id"] for u in data.get("organisationUnits", [])}


def update_level6_ids(org_file: Path, us_mapping: dict, unmapped: list):
    org_data = json.loads(org_file.read_text(encoding="utf-8"))

    updated = 0
    for ou in org_data.get("organisationUnits", []):
        if ou.get("level") == 6:
            norm_name = normalize_name(ou.get("name", ""))
            if norm_name in us_mapping:
                ou["id"] = us_mapping[norm_name]
                updated += 1
            else:
                unmapped.append({
                    "file": org_file.name,
                    "name": ou.get("name"),
                    "id": ou.get("id"),
                })

    out_file = OUTPUT_DIR / org_file.name.replace("_orgUnit_updated.json", "_orgUnit_fixed.json")
    out_file.write_text(json.dumps(org_data, ensure_ascii=False, indent=4), encoding="utf-8")
    print(f"✅ {org_file.name}: {updated} level=6 orgUnits atualizados → {out_file.name}")


if __name__ == "__main__":
    us_mapping = build_us_mapping(US_FILE)
    unmapped = []

    for org_file in UPDATED_DIR.glob("*_orgUnit_updated.json"):
        update_level6_ids(org_file, us_mapping, unmapped)

    # salva todos os não mapeados em um único ficheiro
    if unmapped:
        UNMAPPED_FILE.write_text(json.dumps(unmapped, ensure_ascii=False, indent=4), encoding="utf-8")
        print(f"⚠️ {len(unmapped)} orgUnits level=6 sem correspondência. Salvos em {UNMAPPED_FILE}")
    else:
        print("🎉 Todos os level=6 foram mapeados com sucesso!")
