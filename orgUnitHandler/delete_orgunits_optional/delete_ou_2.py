import requests

base_url = "https://ccu.misau.gov.mz/prod"
auth = ("sdgts", "sd4Ever!")

session = requests.Session()
session.auth = auth
session.headers.update({"Content-Type": "application/json"})

# org_unit='wD1FI1DIiTe'
org_unit='tio92Vh9nTX'

# Buscar unidades
response = session.get(
    f"{base_url}/api/organisationUnits.json",
    params={
        "filter": ["level:eq:7", f"path:like:/{org_unit}/"],
        "fields": "id",
        "paging": "false"
    }
)

units = response.json().get("organisationUnits", [])
ids = [u["id"] for u in units]

print(f"Total de OUs: {len(ids)}")

for id_ in ids:
    resp = session.delete(f"{base_url}/api/organisationUnits/{id_}")
    if resp.ok:
        print(f"✔ Deletado: {id_}")
    else:
        print(f"✖ Erro {id_}: {resp.status_code} - {resp.text}")
