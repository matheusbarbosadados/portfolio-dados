import pandas as pd

t = pd.read_csv("multiTimeline.csv", skiprows=2)
t.columns = ["mes", "indice"]
t["mes"] = pd.to_datetime(t["mes"])
t["ano"] = t["mes"].dt.year

print(t.dtypes)
print(t.groupby("ano")["indice"].agg(["mean", "min", "max", "count"]).round(1))
print(t.loc[t["indice"].idxmax()])
print(t.loc[t["indice"].idxmin()])

g = pd.read_csv("geoMap.csv", skiprows=2)
g.columns = ["estado", "indice"]
print(len(g))
print(g.to_string(index=False))

for nome in ["relatedEntities.csv", "relatedQueries.csv"]:
    print("=" * 40)
    print(nome)
    with open(nome, encoding="utf-8-sig") as f:
        print(f.read())