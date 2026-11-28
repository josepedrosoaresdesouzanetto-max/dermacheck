# Reprodução no Windows

No contrato 1.1, `download` e `all` obtêm também duas listas pequenas dos pesquisadores, fixadas por commit e SHA-256. Em uma instalação anterior que só tenha os três originais, execute `dermacheck download` antes de `prepare`, ou use `dermacheck all`. Os artefatos de detalhe ficam em `reports/private/`. [Auditoria complementar](auditoria_complementar_final.md)

Pré-requisitos verificados nesta entrega: Git, curl com HTTPS, CPython 3.13 e leitura do repositório privado. Na máquina avaliada, Python foi instalado com o iniciador `py`. Se necessário, instale Python 3.13 x64 com o launcher antes de criar o ambiente. Reserve pelo menos 3 GB livres para uma cópia dos dados, além do espaço para o ambiente Python. [Instaladores oficiais](https://www.python.org/downloads/windows/)

Execute no PowerShell a partir da pasta em que deseja guardar o projeto. A ativação do ambiente é opcional.

```powershell
git clone https://github.com/josepedrosoaresdesouzanetto-max/dermacheck.git
cd dermacheck
py -3.13 -m venv .venv
.\.venv\Scripts\python -m pip install -c requirements-lock.txt -e ".[dev]"
.\.venv\Scripts\python scripts/archive_references.py
.\.venv\Scripts\dermacheck all
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m ruff check .
```

No Linux, use `python3.13 -m venv .venv` e os executáveis em `.venv/bin/`. O arquivo de constraints registra a resolução da execução Windows. A CI executa os testes portáveis em Linux.

| Comando da CLI | Entrada | Resultado |
|---|---|---|
| `dermacheck download` | Catálogo fixo, URLs públicas, disco disponível | Originais e manifesto, com retomada das transferências em `.part` |
| `dermacheck prepare` | Três originais verificados e manifesto | Auditoria completa, tabelas, inventário local, exportações e recibo |
| `dermacheck validate` | Manifesto, originais, recibo e produtos | Recalcula hashes e reconcilia as interfaces com o CSV |
| `dermacheck all` | Diretório inicial vazio ou existente | Executa as três etapas nessa ordem |

`--root DIRETORIO` ou `$env:DERMACHECK_ROOT` muda a raiz comum dos dados e relatórios na CLI. Os comandos acima assumem a raiz do clone. O script de referências aceita `--root`. O arquivo `.env.example` ilustra o nome da variável. Para testar só os contratos portáveis, execute `python -m pytest -m "not real"`. Para a parte real, use `python -m pytest -m real` após preparar os dados.

**Recuperação.** Uma transferência interrompida deixa bytes em `.part`. Rode `download` novamente. Se o servidor recusar a retomada ou o conteúdo parcial falhar no MD5, mova somente o parcial indicado para uma pasta de quarentena e repita o download. Para um original final com hash divergente, preserve-o para investigação e adquira em uma raiz nova. Uma falha na preparação exige repetir `prepare` e `validate` antes do consumo. O recibo `data/manifests/delivery.json` é escrito por último.

Consulte as contagens em `reports/tables/`, o resultado em `reports/validations/audit.json`, os hashes em `data/manifests/` e as evidências detalhadas em `reports/private/`. O notebook abre as tabelas já geradas. [Contrato](contrato_dados.md) · [Aceite](aceite.md)

Para repetir a revisão por uma implementação separada, execute `python scripts/review_delivery.py`. Com duas execuções completas, acrescente `--compare CAMINHO_DO_SEGUNDO_CLONE` para comparar os recibos e os bytes de cada saída. O gráfico do relatório pode ser recriado com `python -m pip install matplotlib==3.10.8` e `python scripts/plot_classes.py`. O notebook pode ser aberto no Jupyter ou VS Code, usando o ambiente do projeto.
