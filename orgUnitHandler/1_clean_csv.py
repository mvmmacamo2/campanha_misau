import os
import pandas as pd

INPUT_DIR = "/home/miguel/PycharmProjects/medicina/orgUnitHandler/source/zambezia/origin/"
OUTPUT_DIR = os.path.join(INPUT_DIR, "clean")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def clean_number(x):
    if pd.isna(x):
        return None
    x = str(x).replace(",", "").strip()
    return int(x) if x.isdigit() else x


def process_file(input_file, output_file):
    # Lê o CSV
    df = pd.read_csv(input_file, sep=",", dtype=str, skip_blank_lines=True)

    # Remove colunas totalmente vazias
    df = df.dropna(axis=1, how="all")

    # Remove linhas totalmente vazias
    df = df.dropna(axis=0, how="all")

    # Remove linhas que só têm "0,0", "0", "nan" ou vazio
    df = df[~df.apply(lambda row: all(str(x).strip() in ["0", "0,0", "nan", ""] for x in row), axis=1)]

    # Limpa números
    df = df.applymap(clean_number)

    # Propaga valores hierárquicos
    df = df.ffill()

    # Salva CSV limpo
    df.to_csv(output_file, index=False, encoding="utf-8")
    print(f"✅ Arquivo limpo salvo em: {output_file}")


def clean_all_csv():
    for file_name in os.listdir(INPUT_DIR):
        if file_name.endswith(".csv") and file_name != "mapping.csv":  # evita mapping se for diferente
            input_file = os.path.join(INPUT_DIR, file_name)
            output_file = os.path.join(OUTPUT_DIR, file_name.replace(".csv", "_clean.csv"))
            process_file(input_file, output_file)


if __name__ == "__main__":
    clean_all_csv()
