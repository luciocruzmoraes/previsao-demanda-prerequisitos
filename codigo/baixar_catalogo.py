"""Baixa os três catálogos de componentes curriculares do portal de dados abertos da UFRN
para dados/catalogo/ (presenciais, semipresenciais e EAD, ~48 MB no total).

Usa a API CKAN do portal. Se o identificador do conjunto ou os nomes dos recursos
mudarem, baixe os arquivos manualmente em https://dados.ufrn.br e salve-os com os nomes
componentes-curriculares-presenciais.csv, componentes-curriculares-semi-presenciais.csv
e componentes-curriculares-ead.csv.
"""
import json
import subprocess
import sys
from caminhos import CATALOGO

PACOTE = "componentes-curriculares"
API = f"https://dados.ufrn.br/api/3/action/package_show?id={PACOTE}"
ALVOS = {  # nome final -> palavra que identifica o recurso
    "componentes-curriculares-semi-presenciais.csv": "semi",
    "componentes-curriculares-ead.csv": "ead",
    "componentes-curriculares-presenciais.csv": "presencia",
}


def curl(url, destino=None):
    # curl em vez de requests: a cadeia TLS do portal não é aceita pelo repositório
    # de certificados padrão do Python
    cmd = ["curl", "-sS", "-L", url] + (["-o", str(destino)] if destino else [])
    return subprocess.run(cmd, check=True, capture_output=destino is None, text=True).stdout


def main():
    CATALOGO.mkdir(parents=True, exist_ok=True)
    recursos = [r for r in json.loads(curl(API))["result"]["resources"]
                if str(r.get("format", "")).upper() == "CSV"]
    usados = set()
    for nome, chave in ALVOS.items():
        destino = CATALOGO / nome
        if destino.exists():
            print(f"já existe: {nome}"); continue
        achado = next((r for r in recursos if r["url"] not in usados and
                       chave in (r.get("name", "") + " " + r["url"]).lower()), None)
        if achado is None:
            print(f"não encontrei o recurso de '{chave}'; baixe {nome} manualmente.")
            continue
        usados.add(achado["url"])
        print(f"baixando {nome} <- {achado['url']}")
        curl(achado["url"], destino)
    return 0


if __name__ == "__main__":
    sys.exit(main())
