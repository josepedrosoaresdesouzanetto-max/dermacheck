# Executar e conferir a integração

Use um checkout de feature/integracao-seis-bases, Python 3.13 e destinos novos. A raiz acadêmica contém LEIA-ME.docx e 02_dados. O ZIP e a árvore extraída devem corresponder ao SHA do inventário. O diretório HAM contém os originais privados e os produtos já auditados da engenharia, incluindo reports/private/pair_evidence.csv e data/processed/lesoes_ml_metadata.parquet. Esses dados podem ser reconstruídos pelo comando dermacheck all do Módulo 1.

```powershell
py -3.13 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -c requirements-lock.txt -e ".[dev,multibase]"
$downloads = Join-Path $env:USERPROFILE Downloads
$zip = Join-Path $downloads 'DermaCheck_FAP-20261129T003610Z-1-001.zip'
$fonte = Join-Path $downloads 'DermaCheck_FAP-20261129T003610Z-1-001\DermaCheck_FAP'
$ham = "../dermacheck"
& $py -m dermacheck.multibase $fonte $zip data/multibase/entrega-1.1 --ham-root $ham
& $py -m dermacheck.multibase $fonte $zip data/multibase/replica-1.1 --ham-root $ham
& $py -m dermacheck.multibase_review data/multibase/entrega-1.1 data/multibase/replica-1.1 data/multibase/revisao-1.1.json
& $py -m dermacheck.multibase_strata data/multibase/entrega-1.1 data/multibase/estratos-1.1
& $py -m dermacheck.multibase_acceptance data/multibase/entrega-1.1 data/multibase/replica-1.1 $ham reports/multibase/inventario_1_1.json reports/private/pares-repro-1.1.csv data/multibase/aceite-repro-1.1.json
& $py scripts/auditar_cartoes.py data/multibase/entrega-1.1 data/multibase/cartoes-1.1
$env:DERMACHECK_ROOT = (Resolve-Path $ham).Path
$env:DERMACHECK_MULTI_OUT = "data/multibase/entrega-1.1"
& $py -m pytest -q
& $py -m ruff check .
```

Para uma instalação autônoma, use o próprio checkout como raiz HAM depois de executar a engenharia original. O leitor Excel está no extra multibase. SQLite acompanha o Python. A importação não executa os notebooks ou os geradores do professor. Em nova versão do pacote, revisar os esquemas e as regras antes de atualizar o hash de entrada.

```python
from pathlib import Path
import pandas as pd

entrega = Path("data/multibase/entrega-1.1")
lesoes = pd.read_parquet(entrega / "multibase_eda.parquet")
resumo = lesoes.groupby("base").maligno.agg(["size", "count", "sum"])
bi = pd.read_csv(entrega / "multibase_bi.csv")
print(resumo, bi.n.sum())
```

size conta linhas, count conta alvos conhecidos e sum soma positivos. Para reproduzir os totais da planilha ampla, use multibase_lesoes.parquet com tipo_unidade. Para comparar pacientes, restrinja a fontes com ID documentado. [Contrato](contrato_multibase.md)

Para selecionar as partições protegidas, use uma lista positiva de valores. Os componentes com partição ML nula ficam fora dos três recortes. O notebook acadêmico 02 usa a divisão anterior.

```python
ml = pd.read_parquet(entrega / "multibase_ml_metadata.parquet")
elegiveis = ml.loc[ml.particao_ml.isin(["treino", "validacao", "teste"])]
assert elegiveis.groupby(["base", "grupo_ml"]).particao_ml.nunique().max() == 1
treino = elegiveis.loc[elegiveis.particao_ml.eq("treino")]
validacao = elegiveis.loc[elegiveis.particao_ml.eq("validacao")]
teste = elegiveis.loc[elegiveis.particao_ml.eq("teste")]
```
