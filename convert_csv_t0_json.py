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
    # data1 = read_csv_file(
    #     'origin/5.1. MP Tool-RURAL-Base_PNCM_30.07.2025 MOSSURIL 02.08.2025.xlsx - Distrito de Mossuril.csv')
    # data2 = read_csv_file(
    #     'origin/5.1. MP Tool-RURAL-Base_PNCM_30.07.2025 MOSSURIL 02.08.2025.xlsx - Distrito de Nacala Velha.csv')
    #

    # save_json(data1, 'mossuril.json')
    # save_json(data2, 'nacala_velha.json')
    # segunda etapa das metas
    # data_nacala = read_csv_file('origin/clean/liupo_clean.csv')
    # save_json(data_nacala, 'data/liupo.json')
    # data_nacala = read_csv_file('origin/clean/old/mossuril.csv')
    # save_json(data_nacala, 'data/mussoril.json')

    # data_nacala = read_csv_file('origin/nacala_velha_novo_04_09_2025.csv')
    # save_json(data_nacala, 'data/nacala_velha_novo_04_09_2025.json')

    data_nacala = read_csv_file('origin/PENDING/fernando2.csv')
    save_json(data_nacala, 'data/old/final_marks2.json')

    print("Adding Data")
