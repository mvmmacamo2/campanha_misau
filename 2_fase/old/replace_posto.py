import json

def update_parents(orgunits_file, mapping_file, output_file):
    # Carrega dados
    with open(orgunits_file, "r", encoding="utf-8") as f:
        org_data = json.load(f)

    with open(mapping_file, "r", encoding="utf-8") as f:
        mapping_data = json.load(f)

    # Cria dicionário {nome: id} para busca rápida
    mapping = {m["orgUnitName"]: m["orgUnitId"] for m in mapping_data}

    updated = 0
    for ou in org_data["organisationUnits"]:
        if ou.get("level") == 4:  # só nível 4
            name = ou["name"].strip().upper()
            # procura no mapping (case-insensitive)
            for m_name, m_id in mapping.items():
                if name == m_name.strip().upper():
                    ou["parent"] = {"id": m_id}
                    updated += 1
                    break

    # Salva resultado
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(org_data, f, ensure_ascii=False, indent=4)

    print(f"✅ Atualização concluída. {updated} orgUnits de nível 4 tiveram o parent atualizado.")


if __name__ == "__main__":
    # update_parents("destiny/orgUnits.json", "data/mapping.json", "orgs/orgUnits_updated.json")
    update_parents("destiny/erati_orgUnit.json", "../../data/old/mapping.json", "orgs/orgUnits_updated.json")
