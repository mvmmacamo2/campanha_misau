import requests

import json
import os

def save_json(data, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def read_json(path):
    with open(path, 'r') as file:
        data = json.load(file)
        return data



def open_directory(directory_path):
    for file_name in os.listdir(directory_path):
        file_path = os.path.join(directory_path, file_name)
        if os.path.isfile(file_path):
            with open(file_path, 'r', encoding='utf-8') as file:
                content = json.loads(file.read())
                yield {'content': content, 'file_path': file_path}



def download_unidade_sanitaria():
    print(f"=== Download ===\n")

    # url = f'https://ccu.misau.gov.mz/dev/api/organisationUnits?fields=code,name,level,parent,shortName,id&level=6&paging=false'
    # url = f'https://ccu.misau.gov.mz/dev/api/organisationUnits?fields=code,name,level,parent,shortName,id&level=4&paging=false'
    url = f'https://sisma.misau.gov.mz/prod/api/organisationUnits?fields=code,name,level,parent,shortName,id&level=4&paging=false'

    # api_headers = {'Authorization': 'Basic ' + 'c2RndHM6c2Q0RXZlciE=', 'Accept': 'application/json',
    #                'Content-Type': 'application/json'}

    api_headers = {'Authorization': 'Basic ' + 'Y2N1bmE6Q3VuYTIwMjIh', 'Accept': 'application/json',
                   'Content-Type': 'application/json'}

    res = requests.get(f"{url}", headers=api_headers, verify=True)

    data = res.json()

    origin_path = f'/unidade_sanitaria/unidadeSanitaria.json'

    save_json(data=data, path=origin_path)


    print(f"=== Downloaded ===\n")




if __name__ == '__main__':

    download_unidade_sanitaria()

    # for page in range(1, 6):
    #     download_events(page_number=page)