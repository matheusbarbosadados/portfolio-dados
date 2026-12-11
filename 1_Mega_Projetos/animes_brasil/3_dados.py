import pandas as pd
import json

t = pd.read_csv("multiTimeline.csv", skiprows=2)
t.columns = ["mes", "indice"]
t = t[t["mes"] != "2026-12"]

g = pd.read_csv("geoMap.csv", skiprows=2)
g.columns = ["estado", "indice"]

mensal = [[m, int(i)] for m, i in zip(t["mes"], t["indice"])]
estados = [[e, int(i)] for e, i in zip(g["estado"], g["indice"])]

print("const MENSAL =", json.dumps(mensal, ensure_ascii=False), ";")
print("const ESTADOS =", json.dumps(estados, ensure_ascii=False), ";")