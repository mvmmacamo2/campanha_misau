# import os
# import json
# import requests
# from helpers import read_json, save_json
#
#
# def post_orgunits_from_folder(folder_path="clean_orgs", response_folder="response"):
#     url = "https://ccu.misau.gov.mz/dev/api/metadata"
#     os.makedirs(response_folder, exist_ok=True)
#
#     api_headers = {
#         'Authorization': 'Basic c2RndHM6c2Q0RXZlciE=',
#         'Accept': 'application/json',
#         'Content-Type': 'application/json'
#     }
#
#     files = [f for f in os.listdir(folder_path) if f.endswith(".json")]
#     if not files:
#         print("⚠️ Nenhum ficheiro JSON encontrado em", folder_path)
#         return
#
#     for file_name in files:
#         file_path = os.path.join(folder_path, file_name)
#         print(f"\n📤 Enviando {file_path} ...")
#
#         try:
#             org_units = read_json(file_path)
#         except Exception as e:
#             print(f"❌ Erro ao ler {file_path}: {e}")
#             continue
#
#         try:
#             res = requests.post(url, data=json.dumps(org_units), headers=api_headers, verify=False)
#             res_json = res.json()
#         except Exception as e:
#             print(f"❌ Erro ao enviar {file_name}: {e}")
#             continue
#
#         response_file = os.path.join(response_folder, f"{os.path.splitext(file_name)[0]}_response.json")
#         save_json(res_json, response_file)
#
#         # Tenta extrair resumo amigável
#         print(f"💾 Resposta salva em {response_file}")
#         try:
#             imported = res_json.get("imported", 0)
#             updated = res_json.get("updated", 0)
#             ignored = res_json.get("ignored", 0)
#             deleted = res_json.get("deleted", 0)
#             print(f"✅ Import Summary: imported={imported}, updated={updated}, ignored={ignored}, deleted={deleted}")
#         except Exception:
#             print("ℹ️ Resposta não contém resumo padrão.")
#             print(res_json)
#
#     print("\n🚀 Finalizado envio de todos os ficheiros em:", folder_path)
#
#
# if __name__ == "__main__":
#     post_orgunits_from_folder("clean_orgs", "response")


import os
import json
import requests
from helpers import read_json, save_json


def post_orgunits_from_folder(folder_path="clean_orgs", response_folder="response"):
    url = "https://ccu.misau.gov.mz/dev/api/metadata"
    os.makedirs(response_folder, exist_ok=True)

    api_headers = {
        'Authorization': 'Basic c2RndHM6c2Q0RXZlciE=',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    files = [f for f in os.listdir(folder_path) if f.endswith(".json")]
    if not files:
        print("⚠️ Nenhum ficheiro JSON encontrado em", folder_path)
        return

    for file_name in files:
        file_path = os.path.join(folder_path, file_name)
        print(f"\n📤 Enviando {file_path} ...")

        try:
            org_units = read_json(file_path)
        except Exception as e:
            print(f"❌ Erro ao ler {file_path}: {e}")
            continue

        try:
            res = requests.post(url, data=json.dumps(org_units), headers=api_headers, verify=False)
            res_json = res.json()
        except Exception as e:
            print(f"❌ Erro ao enviar {file_name}: {e}")
            continue

        # Salvar resposta
        response_file = os.path.join(response_folder, f"{os.path.splitext(file_name)[0]}_response.json")
        save_json(res_json, response_file)
        print(f"💾 Resposta salva em {response_file}")

        # === Extração de resumo real ===
        try:
            response = res_json.get("response", {})
            stats = response.get("stats", {})
            status = response.get("status", res_json.get("status", "UNKNOWN"))

            created = stats.get("created", 0)
            updated = stats.get("updated", 0)
            deleted = stats.get("deleted", 0)
            ignored = stats.get("ignored", 0)
            total = stats.get("total", 0)

            print(f"✅ Import Summary [{status}]: created={created}, updated={updated}, deleted={deleted}, ignored={ignored}, total={total}")

            # Mostrar até 3 mensagens de erro (se existirem)
            type_reports = response.get("typeReports", [])
            error_messages = []
            for t in type_reports:
                for obj in t.get("objectReports", []):
                    for err in obj.get("errorReports", []):
                        error_messages.append(err.get("message"))
            if error_messages:
                print("⚠️ Erros encontrados:")
                for msg in error_messages[:3]:
                    print("   -", msg)
                if len(error_messages) > 3:
                    print(f"   ... (+{len(error_messages)-3} mais)")
        except Exception as e:
            print("ℹ️ Resposta inesperada, não foi possível extrair resumo.")
            print(e)
            print(res_json)

    print("\n🚀 Finalizado envio de todos os ficheiros em:", folder_path)


if __name__ == "__main__":
    # post_orgunits_from_folder("clean_orgs", "response")
    post_orgunits_from_folder("clean_orgs_test", "response")

