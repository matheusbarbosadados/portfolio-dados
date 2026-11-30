import json
import urllib.request
from datetime import datetime
from pathlib import Path

from consolidar import nome_livre

PASTA_SCRIPT = Path(__file__).resolve().parent
URL = (
    "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR"
    "?intrarregiao=UF&formato=application/vnd.geo+json&qualidade=minima"
)

SIGLAS = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO",
    "21": "MA", "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL",
    "28": "SE", "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP", "41": "PR",
    "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF",
}


def main():
    try:
        with urllib.request.urlopen(URL, timeout=60) as resposta:
            dados = json.loads(resposta.read().decode("utf-8"))
    except Exception as erro:
        print(f"Não foi possível baixar o mapa: {erro}")
        return

    sem_sigla = 0
    for feicao in dados.get("features", []):
        codigo = str(feicao.get("properties", {}).get("codarea", ""))
        sigla = SIGLAS.get(codigo)
        if sigla is None:
            sem_sigla += 1
        feicao["properties"] = {"sigla_uf": sigla, "codigo_ibge": codigo}

    total = len(dados.get("features", []))
    pasta = PASTA_SCRIPT / "dashboard"
    pasta.mkdir(exist_ok=True)
    agora = f"{datetime.now():%Y%m%d_%H%M%S}"
    destino = nome_livre(pasta, f"mapa_uf_{agora}", ".geojson")
    with open(destino, "w", encoding="utf-8") as saida:
        json.dump(dados, saida, ensure_ascii=False)

    print(f"Pronto! Arquivo: {destino.name}")
    print(f"Estados no mapa: {total} (esperado: 27) | sem sigla: {sem_sigla}")


if __name__ == "__main__":
    main()