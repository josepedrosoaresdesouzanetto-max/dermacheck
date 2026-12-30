# Comparação dos classificadores

Uma linha por finalista de família. Todas as colunas abaixo usam as mesmas 1.488 imagens de validação e suas 1.117 unidades de particionamento. A função de seleção foi Macro F1. A coluna CV resume as três dobras agrupadas no conjunto de treino.

| Finalista | Configuração escolhida em CV | Macro F1 CV | Macro F1 validação | Acurácia validação |
|---|---|---:|---:|---:|
| Dummy | prior do treino | 0,115 | 0,115 | 67,54% |
| Regressão logística | C=1, sem pesos | 0,203 | 0,189 | 70,23% |
| Árvore | profundidade 12, mínimo 25 por folha, sem pesos | 0,201 | 0,203 | 70,09% |
| Random Forest | 120 árvores, profundidade 8, mínimo 5 por folha, pesos balanced | 0,234 | 0,198 | 39,05% |
| SqueezeNet + regressão logística | tronco congelado, C=0,01, pesos balanced | 0,498 | **0,487** | 67,20% |

**Efeito da busca.** A árvore de referência (profundidade 4, folha 10) obteve 0,183 de Macro F1 na validação. A busca elevou esse valor para 0,203. Na floresta, a ponderação melhorou o Macro F1 de CV de 0,182 para 0,234, mas a referência e a configuração selecionada ficaram praticamente empatadas na validação (0,19784 e 0,19757). Na visão, ponderar as classes elevou o Macro F1 de validação de 0,468 para 0,487 e reduziu a acurácia de 76,48% para 67,20%. A busca comparou 21 configurações, incluindo o dummy, com 63 ajustes de CV. Oito artefatos correspondem às referências e aos finalistas distintos. [Resultados por ajuste](../reports/ml/referencia/cv_results.csv) · [Configurações e benchmarks](../reports/ml/referencia/validation.csv)

| Modelo congelado | Macro F1 teste (IC 95% por grupo) | Acurácia | Acurácia balanceada | F1 ponderado | ROC-AUC macro OvR | AP macro |
|---|---:|---:|---:|---:|---:|---:|
| Árvore tabular | 0,211 (0,184–0,241) | 68,04% | 0,212 | 0,618 | 0,717 | 0,240 |
| SqueezeNet + regressão logística | **0,472 (0,421–0,515)** | 64,84% | 0,580 | 0,681 | 0,883 | 0,479 |

A entrada visual obteve melhor equilíbrio entre as classes nesse teste. A árvore acerta 956 das 1.017 imagens nv e nenhuma das 88 bcc. A visão acerta menos imagens nv (739) e mais imagens em seis das sete classes. A margem entre acurácia global e Macro F1 mostra como a classe predominante influencia a primeira. [Métricas finais](../reports/ml/referencia/test.csv) · [Matrizes de confusão](../reports/ml/referencia/figures/confusao.png)
