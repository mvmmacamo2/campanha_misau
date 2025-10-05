import os
import pandas as pd
from helpers import save_json

# INPUT_DIR = "origin/clean"
# INPUT_DIR = "/home/miguel/PycharmProjects/medicina/origin/clean"
INPUT_DIR = "/home/miguel/PycharmProjects/medicina/2_fase/fonte/clean"
OUTPUT_DIR = "data"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def read_csv_file(file_name: str) -> list[dict]:
    df = pd.read_csv(file_name, dtype=str)  # lê tudo como string
    return df.to_dict(orient='records')


def convert_all_csv_to_json():
    for file_name in os.listdir(INPUT_DIR):
        if file_name.endswith("_clean.csv"):
            input_file = os.path.join(INPUT_DIR, file_name)
            output_file = os.path.join(
                OUTPUT_DIR, file_name.replace("_clean.csv", ".json")
            )

            print(f"📂 Convertendo {input_file} -> {output_file}")
            data = read_csv_file(input_file)
            save_json(data, output_file)

    print("✅ Todos os arquivos convertidos para JSON!")


if __name__ == "__main__":
    convert_all_csv_to_json()
