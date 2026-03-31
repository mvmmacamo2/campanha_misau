# import json
# import uuid
# from pathlib import Path
#
# INPUT_FILE = Path("data/final_marks.json")
# OUTPUT_FILE = Path("events_metas/events_final_marks.json")
#
# PROGRAM_STAGE = "TpBE8wytXdg"
# DATA_ELEMENT_FINAL_MARK = "xfoK4JRUsQS"
#
# # Carregar os dados de entrada
# with open(INPUT_FILE, "r", encoding="utf-8") as f:
#     final_marks = json.load(f)
#
# events_metas = []
#
# for item in final_marks:
#     event = {
#         "programStage": PROGRAM_STAGE,
#         "orgUnit": item["orgUnit"],
#         "event": str(uuid.uuid4())[:11],  # gera um ID curto e único
#         "trackedEntityInstance": item["tei"],
#         "enrollment": item["enrollment"],
#         "dataValues": [
#             {
#                 "dataElement": DATA_ELEMENT_FINAL_MARK,
#                 "value": item["finalMark"]
#             }
#         ]
#     }
#     events_metas.append(event)
#
# # Guardar o resultado
# with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
#     json.dump(events_metas, f, indent=4, ensure_ascii=False)
#
# print(f"{len(events_metas)} eventos gerados e guardados em {OUTPUT_FILE}")


import json
import random
import string
from pathlib import Path
from datetime import date

# INPUT_FILE = Path("final_marks.json")
# OUTPUT_FILE = Path("events_final_marks.json")
INPUT_FILE = Path("data/old/final_marks2.json")
OUTPUT_FILE = Path("events/pendidng/events_final_marks.json")

PROGRAM_STAGE = "TpBE8wytXdg"
DATA_ELEMENT_FINAL_MARK = "xfoK4JRUsQS"

def generate_event_id(length=11):
    """Gera ID tipo DHIS2 com 11 caracteres alfanuméricos (sem travessões)."""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

# Carregar os dados de entrada
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    final_marks = json.load(f)

events = []

for item in final_marks:
    event = {
        "programStage": PROGRAM_STAGE,
        "orgUnit": item["orgUnit"],
        "event": item["eventFinalResult"],
        "eventDate": date.today().strftime("%Y-%m-%d"),
        # "event": generate_event_id(),  # ID único de 11 caracteres
        "trackedEntityInstance": item["tei"],
        "enrollment": item["enrollment"],
        "dataValues": [
            {
                "dataElement": DATA_ELEMENT_FINAL_MARK,
                "value": item["finalMark"]
            }
        ]
    }
    events.append(event)

# Guardar o resultado
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(events, f, indent=4, ensure_ascii=False)

print(f"{len(events)} eventos gerados e guardados em {OUTPUT_FILE}")

