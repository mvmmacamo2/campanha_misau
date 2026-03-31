import pandas as pd

from helpers import save_json


def read_excel_file(file_name: str) -> list[dict]:
    df = pd.read_excel(file_name, engine='openpyxl')
    json_data = df.to_dict(orient='records')
    return json_data


def read_csv_file(file_name: str) -> list[dict]:
    df = pd.read_csv(file_name)
    return df.to_dict(orient='records')


def read_spreadsheet(file_name: str) -> list[dict]:
    if file_name.endswith(".csv"):
        df = pd.read_csv(file_name)
    elif file_name.endswith((".xls", ".xlsx")):
        df = pd.read_excel(file_name, engine='openpyxl')
    else:
        raise ValueError("Unsupported file format.")

    return df.to_dict(orient='records')


if __name__ == '__main__':


    # data_nacala = read_csv_file('origin/clean/rapale_clean.csv')
    # save_json(data_nacala, 'data/rapale.json')

    mapping = read_csv_file('../../old/old/mapping.csv')
    save_json(mapping, '../../data/old/mapping.json')


    print("Adding Data")
