"""Roda o experimento inteiro, na ordem: base -> previsões -> ablação -> análise -> figura.
Tempo total em um notebook de 2 núcleos: cerca de 8 minutos."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
for etapa in ["montar", "rodar", "rodar_bruto", "analise", "figuras"]:
    print(f"\n=== {etapa}.py ===", flush=True)
    runpy.run_module(etapa, run_name="__main__")
