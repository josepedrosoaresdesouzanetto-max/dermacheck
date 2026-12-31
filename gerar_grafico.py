"""Atalho para o gráfico atual das seis bases, sem dados substitutos."""

from pathlib import Path
from runpy import run_path

if __name__ == "__main__":
    run_path(str(Path(__file__).with_name("gerar_grafico_b10.py")), run_name="__main__")
