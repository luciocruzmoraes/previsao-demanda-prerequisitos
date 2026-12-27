"""Caminhos do projeto, relativos à raiz do repositório."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "dados"
DEMANDA = DADOS / "demanda"
CATALOGO = DADOS / "catalogo"
RESULTADOS = RAIZ / "resultados"
ARTIGO = RAIZ / "artigo"
RESULTADOS.mkdir(exist_ok=True)
