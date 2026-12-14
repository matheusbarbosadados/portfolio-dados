from pathlib import Path

import pandas as pd

raiz = Path(__file__).resolve().parent.parent
df = pd.read_csv(raiz / "dados" / "caged_bigquery.csv", dtype=str)
df["cbo_2002"] = df["cbo_2002"].str.replace("-", "", regex=False).str.strip()

codigos = ["212305", "211220", "142330", "212405", "252405", "411030", "413105"]
nomes = df[df["cbo_2002"].isin(codigos)][["cbo_2002", "ocupacao"]]
print(nomes.drop_duplicates().sort_values("cbo_2002").to_string(index=False))

print("\nCódigos da família 2524:")
print(sorted(df[df["cbo_2002"].str[:4] == "2524"]["cbo_2002"].unique()))