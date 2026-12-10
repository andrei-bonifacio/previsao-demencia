"""Verifica dados e executa o notebook integralmente, preservando seus resultados."""
from pathlib import Path
import pandas as pd
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
ARQUIVO = ROOT / "Dados Demência.csv"
NOTEBOOK = ROOT / "Previsao_Demencia_OASIS2.ipynb"
SAIDA = ROOT / "Previsao_Demencia_OASIS2_executado.ipynb"

df = pd.read_csv(ARQUIVO)
assert df.shape == (373, 15), f"Base inesperada: {df.shape}"
assert df["Subject ID"].nunique() == 150
assert df["MRI ID"].is_unique
assert df["CDR"].notna().all()
assert df["nWBV"].between(0, 1).all(), "Escala nWBV possivelmente corrompida"
assert df["ASF"].between(0, 2).all(), "Escala ASF possivelmente corrompida"

n = nbformat.read(NOTEBOOK, as_version=4)
nbformat.validate(n)
assert len(n.cells) == 44, f"Esperadas 44 células; encontradas {len(n.cells)}"
assert all(n.cells[i].cell_type == ("markdown" if i % 2 == 0 else "code") for i in range(44))
executado = NotebookClient(n, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}).execute()
assert not any(output.output_type == "error" for cell in executado.cells if cell.cell_type == "code" for output in cell.get("outputs", []))
nbformat.write(executado, SAIDA)
print(f"Notebook executado com sucesso e salvo em {SAIDA}")
