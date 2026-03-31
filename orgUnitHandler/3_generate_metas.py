# import os
# from helpers import save_json, read_json
# from constants import programStage, program
# from util import generate_random_date
#
#
# DATA_DIR = "metas"
# OUTPUT_DIR = "events_metas"
# os.makedirs(OUTPUT_DIR, exist_ok=True)
#
#
# def make_prefix(file_name: str) -> str:
#     """Cria prefixo de até 6 letras baseado no nome do ficheiro."""
#     base = os.path.splitext(os.path.basename(file_name))[0]
#     # caso especial fixo
#     if base.lower() == "liupo":
#         return "lilpo"
#     base = ''.join(ch for ch in base if ch.isalpha())  # remove números
#     return base[:6].lower().ljust(6, "x")  # garante 6 caracteres
#
#
# def generate_event_id(index: int, prefix: str, total_length: int = 11) -> str:
#     """Gera IDs com tamanho fixo de 11 caracteres."""
#     remaining = total_length - len(prefix)
#     return prefix + str(index).zfill(remaining)
#
#
# def create_events_from_file(input_path: str):
#     """Cria eventos a partir de um ficheiro JSON de dados tabulares."""
#     data = read_json(input_path)
#     base_name = os.path.splitext(os.path.basename(input_path))[0]
#     prefix = make_prefix(base_name)
#     output_path = os.path.join(OUTPUT_DIR, f"{base_name}_events.json")
#
#     event_list = []
#
#     for i, item in enumerate(data, start=1):
#         data_values = []
#
#         for key, value in item.items():
#             # if key not in ["orgUnit", "orgUnitName"]:
#             if key not in ["distrito", "posto_id", "posto", "localidade", "localidade_id", "unidadeSanitaria", "unidadeSanitariaName", "aldeia_id", "aldeia"]:
#                 if isinstance(value, str):
#                     value = value.replace(",", "")
#                 data_values.append({
#                     "dataElement": key,
#                     "value": value
#                 })
#
#         event = {
#             "event": generate_event_id(i, prefix),
#             "program": program,
#             # "orgUnit": item.get("orgUnit"),
#             "orgUnit": item.get("aldeia_id"),
#             "eventDate": generate_random_date(),
#             "programStage": programStage,
#             "status": "COMPLETED",
#             "dataValues": data_values
#         }
#
#         event_list.append(event)
#
#     save_json(event_list, output_path)
#     print(f"✅ Gerados {len(event_list)} eventos para {base_name} (prefixo='{prefix}') → {output_path}")
#     return event_list
#
#
# def create_events_for_all_files(data_dir=DATA_DIR):
#     """Processa todos os ficheiros da pasta data."""
#     files = [f for f in os.listdir(data_dir) if f.endswith(".json")]
#     if not files:
#         print(f"⚠️ Nenhum ficheiro JSON encontrado em {data_dir}")
#         return
#
#     for file_name in files:
#         input_path = os.path.join(data_dir, file_name)
#         create_events_from_file(input_path)
#
#     print("\n🚀 Todos os eventos foram gerados em:", OUTPUT_DIR)
#
#
# if __name__ == "__main__":
#     create_events_for_all_files()


import os
import json
import unicodedata
import re
from helpers import save_json, read_json  # mantive, mas usamos fallback robusto se necessário
from constants import programStage, program
from util import generate_random_date

DATA_DIR = "metas"
OUTPUT_DIR = "events_metas"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def make_prefix(file_name: str) -> str:
    """Cria prefixo de até 6 letras baseado no nome do ficheiro.
    Normaliza acentos e retira caracteres não alfabéticos ASCII."""
    base = os.path.splitext(os.path.basename(file_name))[0]
    # caso especial fixo
    if base.lower() == "liupo":
        return "lilpo"
    # normalize unicode (remove acentos)
    nfkd = unicodedata.normalize('NFKD', base)
    ascii_only = ''.join(ch for ch in nfkd if unicodedata.category(ch)[0] != 'M')  # remove marcas
    letters = ''.join(ch for ch in ascii_only if ch.isalpha())
    prefix = letters[:6].lower().ljust(6, "x")
    return prefix


def generate_event_id(index: int, prefix: str, total_length: int = 11) -> str:
    """Gera IDs com tamanho fixo de total_length caracteres."""
    if len(prefix) >= total_length:
        raise ValueError("prefix length must be smaller than total_length")
    remaining = total_length - len(prefix)
    return prefix + str(index).zfill(remaining)


def load_json_robust(path: str):
    """Tenta carregar JSON de forma resiliente:
    1) json.load normal
    2) NDJSON (uma linha = 1 objeto)
    3) tentativa simples de corrigir vírgulas finais antes de fechar arrays/objetos"""
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # tentar NDJSON (cada linha é um JSON object)
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        objs = []
        for ln in lines:
            try:
                objs.append(json.loads(ln))
            except Exception:
                pass
        if objs:
            return objs

        # tentativa de remover vírgulas antes de ] ou }
        fixed = re.sub(r',\s*(\]|})', r'\1', text)
        try:
            return json.loads(fixed)
        except json.JSONDecodeError as e:
            # falhar com info útil
            raise json.JSONDecodeError(f"Não foi possível parsear JSON (tentativas: normal, ndjson, remove-trailing-commas). Erro: {e.msg}", e.doc, e.pos)


def clean_value(value):
    """Limpeza robusta de valores:
       - strings: remove quebras de linha, espaços duplicados, trata vírgulas decimais e separadores de milhares
       - mantém ints, floats, bools, None como estão"""
    if value is None:
        return None

    # se já for numérico/booleano, retorna
    if isinstance(value, (int, float, bool)):
        return value

    # se for string, limpar
    if isinstance(value, str):
        s = value.strip()
        # normalizar quebras de linha
        s = s.replace('\r\n', ' ').replace('\n', ' ').replace('\r', ' ')
        # colapsar espaços múltiplos
        s = re.sub(r'\s+', ' ', s)
        # remover espaços laterais
        s = s.strip()

        # Detectar padrões numéricos:
        # 1) separador de milhares: "1,234" ou "1,234,567" -> remover vírgulas se houver pontos decimais ausentes
        if re.match(r'^\d{1,3}(?:,\d{3})+(?:\.\d+)?$', s):
            s = s.replace(',', '')

        # 2) decimal com vírgula: "12,34" -> "12.34" (apenas se não houver ponto)
        elif s.count(',') == 1 and '.' not in s and re.match(r'^[+-]?\d+,\d+$', s):
            s = s.replace(',', '.')

        # 3) se string única "-" ou "" -> considerar None
        if s in ("", "-"):
            return None

        # remover vírgulas soltas (caso queiras remover milhares em strings textuais;
        # cuidado se tens texto com vírgulas que queres preservar)
        # se quiseres preservar vírgulas em texto, comenta a próxima linha.
        s = s.replace(',', '')

        return s

    # outros tipos (listas, dicts) — devolve sem alteração
    return value


def create_events_from_file(input_path: str, exclude_keys=None):
    """Cria eventos a partir de um ficheiro JSON de dados tabulares."""
    # carregar JSON robustamente (usa helpers.read_json se preferires; aqui tentamos robustez)
    try:
        data = read_json(input_path)
    except Exception:
        data = load_json_robust(input_path)

    if not isinstance(data, list):
        raise ValueError("Esperado um array de objetos no ficheiro JSON (cada linha = um registo).")

    base_name = os.path.splitext(os.path.basename(input_path))[0]
    prefix = make_prefix(base_name)
    output_path = os.path.join(OUTPUT_DIR, f"{base_name}_events.json")

    # chave de exclusão padrão (mais abrangente)
    default_exclude = [
        "orgunit", "orgunitname", "distrito", "posto_id", "posto", "localidade", "localidade_id",
        "unidadesanitaria", "unidadesanitarianame", "aldeia_id", "aldeia", "eventdate", "id"
    ]
    exclude_keys = set(k.lower().strip() for k in (exclude_keys or []) + default_exclude)

    event_list = []

    for i, item in enumerate(data, start=1):
        if not isinstance(item, dict):
            # ignora linhas que não são objetos
            continue

        data_values = []

        # preferências para orgUnit: tenta aldeia_id, depois orgUnit, depois outro campo que faça sentido
        org_unit = None
        for candidate in ("aldeia_id", "orgUnit", "orgunit", "unidadeSanitaria", "unidadesanitaria", "posto_id"):
            if candidate in item and item.get(candidate) not in (None, ""):
                org_unit = item.get(candidate)
                break

        for raw_key, raw_value in item.items():
            key = raw_key.strip()
            key_lower = key.lower()
            if key_lower in exclude_keys:
                continue

            value = clean_value(raw_value)
            # ignora valores vazios após limpeza
            if value is None or value == "":
                continue

            data_values.append({
                "dataElement": key,
                "value": value
            })

        # tenta usar eventDate do ficheiro se existir e for válido; caso contrário gera
        event_date = item.get("eventDate") or item.get("eventdate") or None
        if event_date in (None, ""):
            event_date = generate_random_date()

        event = {
            "event": generate_event_id(i, prefix),
            "program": program,
            "orgUnit": org_unit,
            "eventDate": event_date,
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
