import glob

for caminho in sorted(glob.glob("*.csv")):
    with open(caminho, encoding="utf-8-sig") as f:
        linhas = f.read().splitlines()
    print("=" * 50)
    print(caminho, "-", len(linhas), "linhas")
    for linha in linhas[:8]:
        print(linha)
    print("...")
    for linha in linhas[-3:]:
        print(linha)