import sys
import requests
import json
from pathlib import Path
from helpers import read_json, save_json


def post_events(origin_file: Path, destination_response_name: str):
    # url = f'https://ccu.misau.gov.mz/treino/api/metadata'
    url = f'https://ccu.misau.gov.mz/prod/api/events'

    api_headers = {
        'Authorization': 'Basic ' + 'c2RndHM6c2Q0RXZlciE=',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    new_events_final_result = read_json(origin_file)

    try:
        # print(new_events_final_result)
        res = requests.post(
            url,
            # data=json.dumps({'events_metas': new_events_final_result}),
            data=json.dumps(new_events_final_result),
            headers=api_headers,
            verify=True,
            timeout=60
        )
    except Exception as e:
        print(f"❌ Erro ao enviar {origin_file.name}: {e}")
        return

    # Salva a resposta
    response_path = Path("../response") / f"{destination_response_name}.json"
    response_path.parent.mkdir(parents=True, exist_ok=True)
    save_json(res.json(), response_path)

    try:
        import_response = res.json()
        import_summary = import_response.get('response', {})

        print(f"✅ {origin_file.name} enviado com sucesso")
        print(
            f"Imported: {import_summary.get('imported', 0)} | "
            f"Updated: {import_summary.get('updated', 0)} | "
            f"Ignored: {import_summary.get('ignored', 0)} | "
            f"Deleted: {import_summary.get('deleted', 0)}"
        )

    except Exception as e:
        print(f"⚠️ Erro ao processar resposta de {origin_file.name}: {e}")


def post_all_org_units(events_dir="generated_org_units_source"):
    events_path = Path(events_dir)
    if not events_path.exists():
        print(f"❌ Pasta '{events_dir}' não encontrada.")
        sys.exit(1)

    event_files = list(events_path.glob("*.json"))
    if not event_files:
        print(f"⚠️ Nenhum arquivo .json encontrado em '{events_dir}'.")
        return

    print(f"📤 Encontrados {len(event_files)} ficheiros para envio...\n")

    for file in event_files:
        base_name = file.stem  # ex: liupo_events
        response_name = f"{base_name}_response"
        post_events(file, response_name)


if __name__ == "__main__":
    post_all_org_units("../generated_org_units_source")
