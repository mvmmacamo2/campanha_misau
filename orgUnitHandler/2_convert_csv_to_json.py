import os
import pandas as pd
import re
from helpers import save_json

ORIGIN_DIR = "source/zambezia/origin/clean/"
OUTPUT_DIR = "metas"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def force_numeric(value):
    if value is None:
        return ""

    if isinstance(value, (int, float)):
        return value

    if isinstance(value, str):
        s = value.strip().replace(" ", "")

        # Substituir vírgula decimal por ponto
        if re.match(r"^-?\d+,\d+$", s):
            s = s.replace(",", ".")

        # Remover separadores de milhares (1,000 ou 1.000)
        s = re.sub(r"(?<=\d)[,.](?=\d{3}\b)", "", s)

        # Tenta converter
        try:
            # Float se tiver ponto decimal
            if "." in s:
                return float(s)
            return int(s)
        except ValueError:
            # Não é número → devolve string original
            return value.strip()

    # Qualquer outro tipo (bool, list, etc.)
    return value


def clean_text(value):
    """Limpa texto removendo quebras de linha e espaços extras."""
    if isinstance(value, str):
        cleaned = (
            value.replace("\r\n", " ")
            .replace("\r", " ")
            .replace("\n", " ")
            .strip()
        )
        return " ".join(cleaned.split())
    return value


def read_spreadsheet(file_path: str) -> list[dict]:
    """Lê CSV/Excel, remove linhas vazias e converte números corretamente."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".csv":
        df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    elif ext in (".xls", ".xlsx"):
        df = pd.read_excel(file_path, engine="openpyxl", dtype=str)
    else:
        raise ValueError(f"Formato não suportado: {ext}")

    # 🔹 Remove linhas totalmente vazias
    df = df.dropna(how="all")

    # 🔹 Limpa e converte cada célula
    for col in df.columns:
        df[col] = df[col].apply(clean_text)
        df[col] = df[col].apply(force_numeric)

    # 🔹 Substitui NaN restantes por string vazia
    df = df.fillna("")


    df = df[~df.apply(lambda x: all(v == "" for v in x), axis=1)]

    return df.to_dict(orient="records")


def convert_all_files(origin_dir: str, output_dir: str):
    files = [f for f in os.listdir(origin_dir) if f.lower().endswith((".csv", ".xls", ".xlsx"))]
    if not files:
        print(f"⚠️ Nenhum ficheiro CSV/Excel encontrado em {origin_dir}")
        return

    for file_name in files:
        input_path = os.path.join(origin_dir, file_name)
        base_name = os.path.splitext(file_name)[0]
        output_path = os.path.join(output_dir, f"{base_name}.json")

        try:
            print(f"📄 Lendo {input_path} ...")
            data = read_spreadsheet(input_path)
            save_json(data, output_path)
            print(f"✅ {len(data)} registos salvos → {output_path}")
        except Exception as e:
            print(f"❌ Erro ao converter {file_name}: {e}")

    print("\n🎯 Conversão concluída com sucesso em:", output_dir)


if __name__ == "__main__":
    convert_all_files(ORIGIN_DIR, OUTPUT_DIR)

