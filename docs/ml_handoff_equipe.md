# Entrega à equipe do DermaCheck

## Artefato experimental selecionado na Fase 2

O novo ponto de entrada para inferência visual é `FrozenPredictor(root, run).predict(lista_de_jpegs_em_bytes)`, em `dermacheck.ml.phase2_inference`. Ele confere o SHA-256 do tronco e da cabeça, aplica a transformação e a temperatura gravadas e retorna N × 7 escores na ordem akiec, bcc, bkl, df, mel, nv, vasc. O caminho da execução deve conter o `freeze.json` e seu diretório privado gerado localmente. A interface histórica e o contrato de metadados do Módulo 1 continuam disponíveis. [Como gerar os arquivos locais](ml_guia_reproducao.md)

Para BI, identifiquem em cada gráfico a origem, a partição, o número de imagens e as classes presentes. A validação interna possui sete classes e participa da seleção. O teste histórico tem sete e sua comparação é exploratória. O painel externo contém seis e perdeu 102 candidatos na triagem de duplicação possível. Para explicabilidade, a tabela de oclusão identifica classe, região, tamanho amostral, mudanças de decisão e queda do escore da classe publicada. O trabalho foi restrito ao Módulo 3. [Resultados para BI](../reports/ml/fase2_avaliacao) · [Dados para explicabilidade](../reports/ml/fase2_robustez/occlusion.csv)

O classificador experimental selecionado é vision-1, um extrator congelado SqueezeNet e uma regressão logística com pesos balanceados sobre 512 atributos de imagem. Sua vantagem de Macro F1 apareceu na validação (0,487) e foi avaliada no teste reservado (0,472). A referência tabular é tree-4, com Macro F1 de teste 0,211. São abordagens distintas com interfaces de entrada distintas. [Comparação completa](ml_comparacao_modelos.md)

| Integrante | Material entregue | Como usar |
|---|---|---|
| Engenharia | preflight.json, partition_counts.csv e independent_review.json | Confirmar os hashes e grupos antes de trocar a versão dos dados. |
| EDA | subgroups_tree.csv e subgroups_vision.csv | Comparar o perfil dos erros com a composição de cada estrato. |
| ML | Modelos locais em private/, seleção assinada por hashes e código de treino | Reproduzir no mesmo ambiente e validar antes de usar resultados novos. |
| Explicabilidade | permutation.csv, occlusion.csv, figuras e matrizes | Usar o conjunto de validação para ampliar a investigação. Separar interpretação algorítmica de evidência médica. |
| BI | CSVs agregados em reports/ml/referencia/ | Importar test.csv para comparação final e validation.csv para seleção. Em matrix_vision.csv, linhas são classes reais e colunas são previsões. Despivotar as sete colunas e somar as contagens. |
| Apresentação | relatório técnico, limitações, contribuição e figuras PNG | Citar licença, publicação e unidade de avaliação. Apresentar Macro F1, intervalos e erros com suporte. |

**Leitura e inferência experimental local.** No exemplo abaixo, as entradas vêm da HAM10000 já reconciliada. Carregue somente os artefatos produzidos pela equipe com procedência e hash verificados. Um joblib pode executar código durante a desserialização. Ajuste a pasta para a execução local reconstruída.

```python
import json
from pathlib import Path
import pandas as pd
from dermacheck.metadata import FEATURES
from dermacheck.ml.inference import load_local, predict_metadata
from dermacheck.ml.vision import extract

root = Path(".")
run = root / "reports/ml/referencia"
rows = pd.read_csv(run / "validation.csv").set_index("id")
choice = json.loads((run / "selection.json").read_text())
sample = pd.read_parquet(root / "data/processed/lesoes_ml_metadata.parquet").iloc[:4]
tab = rows.loc[choice["tabular"]]
tab_model = load_local(run / tab.artifact, tab.sha256)
tab_scores = predict_metadata(tab_model, sample[FEATURES])
visual = rows.loc[choice["vision"]]
visual_model = load_local(run / visual.artifact, visual.sha256)
embeddings, timing = extract(root, sample)
visual_scores = visual_model.predict_proba(embeddings)
print(visual_model.classes_, visual_scores.shape)
```

A ordem é akiec, bcc, bkl, df, mel, nv, vasc. O modelo não deve receber fotografias de usuários para decisão clínica. A equipe pode usar os gráficos em apresentações ou o CSV correspondente para recriá-los. [Guia de reprodução](ml_guia_reproducao.md) · [Pasta de resultados](../reports/ml/referencia)
