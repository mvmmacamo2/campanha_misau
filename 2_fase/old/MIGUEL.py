import pandas as pd

# Caminho do arquivo original
input_file = "../../origin/rapale.csv"
output_file = "../../origin/clean/rapale_clean.csv"

# Lê o CSV (com separador vírgula, ignorando linhas extras)
df = pd.read_csv(input_file, sep=",", dtype=str, skip_blank_lines=True)

# Remove colunas totalmente vazias
df = df.dropna(axis=1, how="all")

# Remove linhas totalmente vazias
df = df.dropna(axis=0, how="all")

# Remove linhas que só têm "0,0" ou zeros
df = df[~df.apply(lambda row: all(str(x).strip() in ["0", "0,0", "nan", ""] for x in row), axis=1)]

# Função para limpar números
def clean_number(x):
    if pd.isna(x):
        return None
    x = str(x).replace(",", "").strip()
    return int(x) if x.isdigit() else x

# Aplica limpeza em todas as colunas numéricas
df = df.applymap(clean_number)

# Preenche hierarquia para frente (propaga valores do bloco anterior)
df = df.ffill()

# Salva o resultado
df.to_csv(output_file, index=False, encoding="utf-8")

print("✅ Arquivo limpo salvo em:", output_file)
