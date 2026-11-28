# Reprodução do Módulo 3

A execução de referência foi feita em Python 3.13.5 com as versões fixadas em requirements-ml-lock.txt. Use uma pasta nova para os resultados. O repositório contém métricas e figuras agregadas. Modelos joblib, predições por imagem, manifestos individuais, pesos ONNX e cache de embeddings ficam locais. O ramo de visão utiliza o modelo oficial SqueezeNet 1.1 do ONNX Model Zoo, verificado por SHA-256. [Proveniência dos pesos](https://github.com/onnx/models/tree/c5cae0f1942c8d7727372c7b1f6b485aa39e4421/validated/vision/classification/squeezenet) · [Licença e atribuição dos dados](fontes_e_licencas.md)

```powershell
git clone --branch feature/machine-learning https://github.com/josepedrosoaresdesouzanetto-max/dermacheck.git
cd dermacheck
py -3.13 -m venv .venv
.\.venv\Scripts\python -m pip install -c requirements-ml-lock.txt -e ".[dev,ml]"
.\.venv\Scripts\dermacheck all
.\.venv\Scripts\dermacheck-ml --out reports/ml/minha_execucao
.\.venv\Scripts\python -m dermacheck.ml.review --run reports/ml/minha_execucao
$env:DERMACHECK_ML_RUN = "reports/ml/minha_execucao"
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m ruff check .
```

Em um checkout que já tenha completado o Módulo 1, basta validar os dados existentes. Rode a CLI na raiz de um checkout limpo para que o SHA de Git identifique o código utilizado. O identificador da execução combina diretório, commit e horário UTC de run.json. O registro de cada modelo usa o campo id em validation.csv. search_seconds refere-se à busca completa da família e se repete nas duas linhas quando existem dois artefatos distintos. O arquivo preflight.json registra o hash do recibo e da entrada Parquet. O manifesto de partições preserva image_id, lesion_id, split_group, dx e partition. Os folds internos guardam imagem, grupo e número da dobra.

**Repetição independente.** Execute novamente em outro clone e venv, no mesmo commit e usando o mesmo conjunto de dados. Uma raiz de dados nova começa sem cache. Para comparar as duas execuções locais, passe `--compare CAMINHO_DA_SEGUNDA_EXECUCAO` ao comando de review. A verificação confronta partições, folds, candidatos selecionados e escores por imagem. O tempo, o pico de memória e os metadados de serialização podem variar. O cache valida conteúdo e leva em conta pesos, IDs e ordem, recibo dos dados, implementação da extração, versão do OpenCV e máscara. A publicação dos produtos ocorre somente ao final, em um destino novo. A reprodução não exige GPU.

O teste real de inferência procura DERMACHECK_ML_RUN ou a entrega de referência local. Em uma máquina sem os modelos individuais ele é pulado; para verificar essa parte é preciso executar o treinamento. A CI instala as dependências ML e executa os casos portáveis. A suíte completa também revalida os dados exigidos pelo Módulo 1.
