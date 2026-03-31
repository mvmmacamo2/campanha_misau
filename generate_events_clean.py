import os
from helpers import save_json, read_json
from constants import programStage, program
from util import generate_random_date


DATA_DIR = "data2"
OUTPUT_DIR = "events"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def make_prefix(file_name: str) -> str:
    """Cria prefixo de até 6 letras baseado no nome do ficheiro."""
    base = os.path.splitext(os.path.basename(file_name))[0]
    # caso especial fixo
    if base.lower() == "liupo":
        return "lilpo"
    base = ''.join(ch for ch in base if ch.isalpha())  # remove números
    return base[:6].lower().ljust(6, "x")  # garante 6 caracteres


def generate_event_id(index: int, prefix: str, total_length: int = 11) -> str:
    """Gera IDs com tamanho fixo de 11 caracteres."""
    remaining = total_length - len(prefix)
    return prefix + str(index).zfill(remaining)


def create_events_from_file(input_path: str):
    """Cria eventos a partir de um ficheiro JSON de dados tabulares."""
    data = read_json(input_path)
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    prefix = make_prefix(base_name)
    output_path = os.path.join(OUTPUT_DIR, f"{base_name}_events.json")

    event_list = []

    for i, item in enumerate(data, start=1):
        data_values = []

        for key, value in item.items():
            # if key not in ["orgUnit", "orgUnitName"]:
            if key not in ["orgUnit", "orgUnitName", "distrito", "posto_id", "posto", "localidade_id", "localidade","unidadeSanitaria","unidadeSanitariaName"]:
                if isinstance(value, str):
                    value = value.replace(",", "")
                data_values.append({
                    "dataElement": key,
                    "value": value
                })

        event = {
            # "event": generate_event_id(i, prefix),
            "program": program,
            "orgUnit": item.get("orgUnit"),
            "eventDate": generate_random_date(),
            "programStage": programStage,
            "status": "COMPLETED",
            "dataValues": data_values
        }

        event_list.append(event)

    save_json(event_list, output_path)
    print(f"✅ Gerados {len(event_list)} eventos para {base_name} (prefixo='{prefix}') → {output_path}")
    return event_list


def create_events_for_all_files(data_dir=DATA_DIR):
    """Processa todos os ficheiros da pasta data."""
    files = [f for f in os.listdir(data_dir) if f.endswith(".json")]
    if not files:
        print(f"⚠️ Nenhum ficheiro JSON encontrado em {data_dir}")
        return

    for file_name in files:
        input_path = os.path.join(data_dir, file_name)
        create_events_from_file(input_path)

    print("\n🚀 Todos os eventos foram gerados em:", OUTPUT_DIR)


if __name__ == "__main__":
    create_events_for_all_files()
