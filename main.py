"""Executa o projeto de ponta a ponta: notebooks (geram dados, modelo e reports/data/*.json) e relatório HTML.

Uso:  python main.py
Tudo é sintético e usa semente fixa; o resultado é o mesmo a cada execução (leva alguns minutos).
"""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
NOTEBOOKS = ["00_dados_sinteticos", "01_exploracao", "02_modelagem", "03_explicabilidade", "04_incerteza_diagnostico"]


def main() -> None:
    for nb in NOTEBOOKS:
        print(f"Executando {nb} ...")
        subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
                        "--ExecutePreprocessor.timeout=1800", str(RAIZ / "notebooks" / f"{nb}.ipynb")],
                       check=True, cwd=RAIZ / "notebooks")
    print("Gerando relatório ...")
    subprocess.run([sys.executable, "-m", "src.gerar_relatorio"], check=True, cwd=RAIZ)
    print("Pronto: reports/relatorio.html")


if __name__ == "__main__":
    main()
