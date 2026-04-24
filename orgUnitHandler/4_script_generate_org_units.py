import json
import pandas
import os




def create_ou_payload(row, id_key, name_key, parent_id):

    return {
        'id': row[id_key],
        'name': row[name_key],
        'shortName': row[name_key],
        'openingDate': "1970-01-01",
        'parent': {
            'id': parent_id
        }
    }

SOURCE_DIR = "source/sofala/origin/clean"

# files = os.listdir("source/zambezia/origin/clean/")
files = os.listdir(f"{SOURCE_DIR}")
# files = os.listdir("source/")

f = open("sisma_ous.txt", "r", encoding="utf8")
sisma_ous = json.loads(f.read())
f.close()

sisma_data = {ou['id']:ou for ou in sisma_ous['organisationUnits']}

for index, file in enumerate(files):

    print("Reading source file", file, index, "of", len(files))

    # data_frame = pandas.read_csv(f"source/clean/{file}")
    data_frame = pandas.read_csv(f"{SOURCE_DIR}/{file}")
    # data_frame = pandas.read_csv(f"source/{file}")
    print("Source Rows", data_frame.shape[0])

    postos_dict = dict()
    localidades_dict = dict()
    unidades_sanitarias_dict = dict()
    aldeia_dict = dict()


    result = []

    postos = []
    localidades = []
    unidades_sanitarias = []
    aldeias = []

    distrito = data_frame.iloc[0]['distrito']
    print("ID DISTRITO", distrito)

    print("Building postos")
    for index, row in data_frame.iterrows():
        if pandas.isnull(row['posto']) is False:
            if row['posto_id'] not in postos_dict:
                postos.append(create_ou_payload(row=row, id_key='posto_id', name_key='posto', parent_id=distrito))
                postos_dict[row['posto_id']] = True


    print("Building localidades")
    for index, row in data_frame.iterrows():
        if pandas.isnull(row['localidade']) is False:
            if row['localidade_id'] not in localidades_dict:
                localidades.append(create_ou_payload(row=row, id_key='localidade_id', name_key='localidade', parent_id=row['posto_id']))
                localidades_dict[row['localidade_id']] = True

    
    print("Building unidades sanitarias")
    for index, row in data_frame.iterrows():
        if pandas.isnull(row['unidadeSanitaria']) is False:
            if row['unidadeSanitaria'] not in unidades_sanitarias_dict:
                print(unidades_sanitarias_dict)
                new_unidades_sanitaria = sisma_data[row['unidadeSanitaria']]
                new_unidades_sanitaria['parent']['id'] = row['localidade_id']
                unidades_sanitarias.append(new_unidades_sanitaria)
                unidades_sanitarias_dict[row['unidadeSanitaria']] = True


    print("Building aldeias")
    for index, row in data_frame.iterrows():
        if pandas.isnull(row['aldeia']) is False:
            if row['aldeia_id'] not in aldeia_dict:
                aldeias.append(create_ou_payload(row=row, id_key='aldeia_id', name_key='aldeia', parent_id=row['unidadeSanitaria']))
                aldeia_dict[row['aldeia_id']] = True





    print("Postos", len(postos))
    print("Localidades", len(localidades))
    print("US", len(unidades_sanitarias))
    print("Aldeias", len(aldeias))

    
    result.extend(postos)
    result.extend(localidades)
    result.extend(unidades_sanitarias)
    result.extend(aldeias)


    # with open(f"generated_org_units_source/{file}.json", "w", encoding="utf8") as f:
    with open(f"orgunits/{file}.json", "w", encoding="utf8") as f:
        f.write(json.dumps({'organisationUnits': result}))




