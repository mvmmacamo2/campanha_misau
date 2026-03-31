# import os
# import pandas as pd
# from helpers import save_json
#
# ORIGIN_DIR = "origin/clean"
# OUTPUT_DIR = "data2"
#
# os.makedirs(OUTPUT_DIR, exist_ok=True)
#
#
# def read_spreadsheet(file_name: str) -> list[dict]:
#     """Read CSV or Excel file and convert to list of dicts."""
#     if file_name.endswith(".csv"):
#         df = pd.read_csv(file_name)
#     elif file_name.endswith((".xls", ".xlsx")):
#         df = pd.read_excel(file_name, engine="openpyxl")
#     else:
#         raise ValueError(f"Unsupported file format: {file_name}")
#     return df.to_dict(orient="records")
#
#
# def convert_all_files(origin_dir: str, output_dir: str):
#     """Convert all CSV/XLSX files in origin_dir to JSON in output_dir."""
#     files = [f for f in os.listdir(origin_dir) if f.endswith((".csv", ".xls", ".xlsx"))]
#     if not files:
#         print(f"⚠️ No CSV or Excel files found in {origin_dir}")
#         return
#
#     for file_name in files:
#         input_path = os.path.join(origin_dir, file_name)
#         base_name = os.path.splitext(file_name)[0]
#         output_path = os.path.join(output_dir, f"{base_name}.json")
#
#         try:
#             print(f"📄 Reading {input_path} ...")
#             data = read_spreadsheet(input_path)
#             save_json(data, output_path)
#             print(f"✅ Saved JSON → {output_path} ({len(data)} records)")
#         except Exception as e:
#             print(f"❌ Error converting {file_name}: {e}")
#
#     print("\n🎯 Conversion completed for all files in:", origin_dir)
#
#
# if __name__ == "__main__":
#     convert_all_files(ORIGIN_DIR, OUTPUT_DIR)


# import os
# import pandas as pd
# from helpers import save_json
#
# ORIGIN_DIR = "origin/clean"
# OUTPUT_DIR = "data2"
#
# os.makedirs(OUTPUT_DIR, exist_ok=True)
#
#
# def read_spreadsheet(file_name: str) -> list[dict]:
#     """Read CSV or Excel file and convert to list of dicts, ensuring numbers stay numeric."""
#     if file_name.endswith(".csv"):
#         df = pd.read_csv(file_name)
#     elif file_name.endswith((".xls", ".xlsx")):
#         df = pd.read_excel(file_name, engine="openpyxl")
#     else:
#         raise ValueError(f"Unsupported file format: {file_name}")
#
#     # 🔧 Convert possible numeric columns to real numbers
#     for col in df.columns:
#         df[col] = pd.to_numeric(df[col], errors="ignore")
#
#     # Remove NaN values (optional)
#     df = df.fillna("")
#
#     return df.to_dict(orient="records")
#
#
# def convert_all_files(origin_dir: str, output_dir: str):
#     """Convert all CSV/XLSX files in origin_dir to JSON in output_dir."""
#     files = [f for f in os.listdir(origin_dir) if f.endswith((".csv", ".xls", ".xlsx"))]
#     if not files:
#         print(f"⚠️ No CSV or Excel files found in {origin_dir}")
#         return
#
#     for file_name in files:
#         input_path = os.path.join(origin_dir, file_name)
#         base_name = os.path.splitext(file_name)[0]
#         output_path = os.path.join(output_dir, f"{base_name}.json")
#
#         try:
#             print(f"📄 Reading {input_path} ...")
#             data = read_spreadsheet(input_path)
#             save_json(data, output_path)
#             print(f"✅ Saved JSON → {output_path} ({len(data)} records)")
#         except Exception as e:
#             print(f"❌ Error converting {file_name}: {e}")
#
#     print("\n🎯 Conversion completed for all files in:", origin_dir)
#
#
# if __name__ == "__main__":
#     convert_all_files(ORIGIN_DIR, OUTPUT_DIR)


import os
import pandas as pd
from helpers import save_json

ORIGIN_DIR = "origin/clean"
OUTPUT_DIR = "data2"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def force_numeric(value):
    """Converts numeric-looking strings to real int/float."""
    if isinstance(value, str):
        value = value.strip()
        if value == "":
            return value
        # Try int or float conversion
        try:
            if "." in value:
                return float(value)
            else:
                return int(value)
        except ValueError:
            return value
    return value


def read_spreadsheet(file_name: str) -> list[dict]:
    """Read CSV or Excel file and ensure numeric values stay numeric."""
    if file_name.endswith(".csv"):
        df = pd.read_csv(file_name)
    elif file_name.endswith((".xls", ".xlsx")):
        df = pd.read_excel(file_name, engine="openpyxl")
    else:
        raise ValueError(f"Unsupported file format: {file_name}")

    # Convert possible numeric columns to real numbers
    for col in df.columns:
        df[col] = df[col].apply(force_numeric)

    # Replace NaN with empty string
    df = df.fillna("")

    return df.to_dict(orient="records")


def convert_all_files(origin_dir: str, output_dir: str):
    """Convert all CSV/XLSX files in origin_dir to JSON in output_dir."""
    files = [f for f in os.listdir(origin_dir) if f.endswith((".csv", ".xls", ".xlsx"))]
    if not files:
        print(f"⚠️ No CSV or Excel files found in {origin_dir}")
        return

    for file_name in files:
        input_path = os.path.join(origin_dir, file_name)
        base_name = os.path.splitext(file_name)[0]
        output_path = os.path.join(output_dir, f"{base_name}.json")

        try:
            print(f"📄 Reading {input_path} ...")
            data = read_spreadsheet(input_path)
            save_json(data, output_path)
            print(f"✅ Saved JSON → {output_path} ({len(data)} records)")
        except Exception as e:
            print(f"❌ Error converting {file_name}: {e}")

    print("\n🎯 Conversion completed for all files in:", origin_dir)


if __name__ == "__main__":
    convert_all_files(ORIGIN_DIR, OUTPUT_DIR)


