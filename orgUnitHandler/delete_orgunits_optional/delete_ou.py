import requests
import json

base_url = "https://ccu.misau.gov.mz/prod"
auth = ("sdgts", "sd4Ever!")
headers = {"Content-Type": "application/json"}

# Carregue sua lista de IDs (ex: do JSON da query anterior)
response = requests.get(
    # f"{base_url}/api/organisationUnits.json?level=7&ou=LEVEL-1&fields=id&paging=false",
    f"https://ccu.misau.gov.mz/prod/api/organisationUnits.json?filter=level:eq:7&filter=path:like:/tio92Vh9nTX/&fields=id&paging=false",
    auth=auth
)
units = response.json()["organisationUnits"]
ids = [unit["id"] for unit in units]

for id_ in ids:
    del_url = f"{base_url}/api/organisationUnits/{id_}"
    resp = requests.delete(del_url, auth=auth)
    if resp.status_code == 200:
        print(f"Deletado: {id_}")
    else:
        print(f"Erro ao deletar {id_}: {resp.status_code} - {resp.text}")
