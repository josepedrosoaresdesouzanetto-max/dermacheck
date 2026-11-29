# DermaCheck • relatório técnico de Machine Learning

## Resultado da segunda rodada

A MobileNetV3 Small congelada com 576 atributos, cabeça logística C=0,01, ponderação intermediária e temperatura 0,98370 foi selecionada na Fase 2. O Macro F1 de validação passou de 0,487 para 0,534. O recall médio caiu de 57,2% para 53,4% e houve dois acertos a menos em mel. O teste da primeira rodada já era conhecido e foi usado somente depois do congelamento, em comparação exploratória. Em 135 lesões de Barcelona, a diferença de Macro F1 foi +0,027, com intervalo de 95% que inclui zero. Os resultados abaixo preservam o registro da primeira rodada. [Relatório completo da Fase 2](ml_otimizacao_fase2.md) · [Análise dos erros](ml_analise_erros_avancada.md) · [Painel externo](ml_validacao_externa.md)

Módulo 3 · FAP 2026 · Experimento interno HAM10000 v4.0 · 28/11/2026

## 1. Resumo executivo

A transferência visual com SqueezeNet congelada obteve Macro F1 de 0,487 na validação e 0,472 em teste reservado. A melhor abordagem tabular atingiu 0,203 e 0,211, respectivamente. A leitura muda se a equipe considera apenas acurácia: no teste, a árvore tabular acertou mais imagens, mas não identificou nenhum exemplo de três classes. Na decisão experimental, o desempenho por classe teve prioridade.

## 2. Objetivo do Machine Learning

Estimar a classe publicada de uma observação entre sete alternativas e medir o quanto o resultado depende da modalidade de entrada. O critério formal de seleção foi Macro F1 de validação entre os finalistas escolhidos por CV no treino. [Protocolo](ml_metodologia.md)

## 3. Contexto do DermaCheck

O Módulo 1 identificou grupos que unem imagens possivelmente relacionadas. O Módulo 3 consome seu contrato 1.1, sem refazer a rotulagem ou remover os casos sinalizados para revisão. As figuras e tabelas permitem que o Módulo 4 estude comportamento dos classificadores e o Módulo 5 apresente resultados agregados.

## 4. Descrição dos dados

O depósito HAM10000 fornece dermatoscopias e metadados de quatro subcoleções. A unidade é a imagem. Das 10.015 observações, 6.705 são nv (66,95%), 1.113 mel, 1.099 bkl, 514 bcc, 327 akiec, 142 vasc e 115 df. A contagem de observações difere da contagem de 7.470 IDs de lesão. [Auditoria de entrada](../reports/ml/referencia/preflight.json)

## 5. Auditoria pré-modelagem

A CLI verificou a integridade dos originais e produtos, o recibo SHA-256 do Módulo 1, as chaves e o vínculo entre os rótulos do Parquet e do CSV original. Recontamos 1.956 lesões com várias imagens, dois pares idênticos, 20 vínculos entre lesões e 27 linhas cujo grupo difere do ID de lesão. Todas as 479 imagens na fila de qualidade entraram na população elegível. Encontramos 57 idades, 57 registros de sexo e 234 localidades ausentes. Os 50 testes da engenharia passaram antes da implementação.

## 6. Definição do problema

Para a classificação tabular, X contém somente idade, sexo registrado e localização anatômica. Na classificação visual, X contém representações calculadas dos pixels. O alvo dx é categórico nas duas modalidades. Não existe classe de risco nem inferência para tratamento. A distribuição de novas fontes pode diferir substancialmente da estudada.

## 7. Estratégia de particionamento

Dividimos os 7.450 grupos técnicos após verificar uma única classe por grupo. A estratificação em duas etapas, com semente 2026, atua sobre grupos ordenados. O percentual de imagens é consequência do número de vistas em cada grupo.

| Partição | Grupos técnicos | Lesões publicadas | Imagens | % das imagens |
|---|---:|---:|---:|---:|
| Treino | 5.215 | 5.228 | 6.997 | 69,87 |
| Validação | 1.117 | 1.121 | 1.488 | 14,86 |
| Teste | 1.118 | 1.121 | 1.530 | 15,28 |

Todas as partições incluem as sete classes. O grupo df tem somente 11 grupos de teste. As três dobras internas foram construídas exclusivamente sobre o treino. [Suportes por classe](../reports/ml/referencia/partition_counts.csv)

## 8. Prevenção de vazamento

Os 35 vínculos da auditoria que exigem agrupamento, incluindo os 20 entre IDs de lesão diferentes, foram verificados contra as partições. O esquema de inferência tabular rejeita colunas extras. IDs, caminhos, método de confirmação e subcoleção ficam fora de X. Cada dobra ajusta seu próprio pipeline. A seleção e os hashes dos modelos foram gravados antes da inferência de teste. A unidade de controle é o grupo técnico. A ausência de identificador de paciente impede garantir independência entre pessoas. [Registro da seleção](../reports/ml/referencia/selection.json)

## 9. Pré-processamento

O ColumnTransformer aprende a mediana da idade, cria indicador quando há nulos no ajuste e padroniza a saída numérica. Sexo e localização recebem um marcador explícito de ausência e codificação one-hot com categorias desconhecidas ignoradas. Na visão, redimensionamos o menor lado a 256 pixels, preservamos a proporção, recortamos 224 × 224 ao centro e normalizamos os canais RGB pela média e desvio do pré-treinamento. A última concatenação Fire fornece 512 canais após média espacial. Um StandardScaler ajustado no treino precede a cabeça logística.

## 10. Algoritmos investigados

Comparamos dummy de prior, regressão logística multinomial, árvore, Random Forest e transferência visual com SqueezeNet 1.1 ImageNet/ONNX e regressão logística. O extrator permaneceu congelado. Os pesos oficiais têm 4.956.208 bytes e SHA-256 fixado; a implementação verifica o download antes da carga. Processamos lotes de até 16 imagens no backend CPU. A detecção de OpenCL pelo runtime não foi usada para alegar ganho de GPU. [Diagnóstico](ml_diagnostico_ambiente.md) · [Registro da execução](../reports/ml/referencia/run.json)

## 11. Baselines

O dummy atribuiu a classe majoritária ao decidir por argmax. Na validação obteve 67,54% de acurácia e 0,115 de Macro F1. As referências tabulares sem busca obtiveram Macro F1 de 0,189 para a regressão, 0,183 para a árvore e 0,198 para a floresta. [Resultados de validação](../reports/ml/referencia/validation.csv)

## 12. Otimização dos hiperparâmetros

Foram avaliadas 21 configurações em três dobras, com 63 ajustes. Variaram C, ponderação por classe, profundidade e mínimo por folha conforme a família. Os pesos balanceados dependem das frequências do treino da dobra. O maior ganho de validação dentro da família visual foi de aproximadamente 0,019 de Macro F1 ante sua referência; a diferença representa esta busca limitada. Nenhuma etapa sintetizou registros. A validação da floresta mostrou que melhoria em CV pode não se repetir em uma partição específica. [Tabela de candidatos e tempos](../reports/ml/referencia/cv_results.csv)

## 13. Avaliação dos modelos

No teste, a visão atingiu Macro F1 de 0,472 (intervalo percentil 95% de 0,421 a 0,515) e acurácia balanceada de 0,580. A árvore atingiu 0,211 (0,184 a 0,241) e 0,212. O bootstrap sorteou com reposição 1.118 grupos por réplica, carregando todas as imagens de cada grupo, em 500 réplicas. Quando cada grupo recebe o mesmo peso total, o Macro F1 é 0,496 para visão e 0,204 para árvore. Essa análise complementa a métrica primária por imagem. [Tabela final](../reports/ml/referencia/test.csv)

## 14. Matrizes de confusão

As matrizes têm linha real e coluna prevista. A intensidade da figura normaliza por linha. Os números são contagens de imagens. A diagonal da visão soma 992 acertos, a da árvore soma 1.041. A leitura por linha revela diferenças que o total de acertos encobre. [Figura com as duas matrizes](../reports/ml/referencia/figures/confusao.png)

## 15. Resultados por classe

| dx | Suporte teste | Precisão visual | Recall visual | F1 visual | Falsos negativos |
|---|---:|---:|---:|---:|---:|
| akiec | 46 | 0,220 | 0,522 | 0,310 | 22 |
| bcc | 88 | 0,420 | 0,568 | 0,483 | 38 |
| bkl | 176 | 0,393 | 0,409 | 0,401 | 104 |
| df | 16 | 0,220 | 0,688 | 0,333 | 5 |
| mel | 164 | 0,325 | 0,494 | 0,392 | 83 |
| nv | 1.017 | 0,935 | 0,727 | 0,818 | 278 |
| vasc | 23 | 0,500 | 0,652 | 0,566 | 8 |

Recall usa a classe real como denominador. Precisão usa as imagens previstas naquela classe. F1 é a média harmônica das duas medidas. O suporte de df e vasc exige cautela ao interpretar diferenças de poucos casos. [Por classe e AP da visão](../reports/ml/referencia/class_vision.csv) · [Por classe da árvore](../reports/ml/referencia/class_tree.csv)

## 16. Análise de falsos negativos

Das 164 imagens mel, a visão classificou 81 como mel e 83 como outras classes. A árvore identificou 23 e classificou 141 como outras classes. Na visão, bkl e nv responderam por 54 das 83 divergências. No sentido inverso, a visão atribuiu mel a 118 imagens nv. São desacordos com os rótulos da base neste experimento retrospectivo. [Matriz visual](../reports/ml/referencia/matrix_vision.csv)

## 17. Explicabilidade

Na validação, embaralhar a localização reduziu o Macro F1 tabular em 0,038 em média e embaralhar a idade reduziu em 0,034. A perturbação visual de centro e canto em imagens de validação mostrou que a predição também depende do enquadramento. Os resultados não identificam causas biológicas. [Evidências e integração com XAI](ml_explicabilidade.md)

## 18. Robustez e possíveis vieses

As acurácias da visão variaram de 40,5% a 93,0% entre as subcoleções de teste, com distribuição de classes e suportes distintos. Nas 39 imagens de teste com algum atributo ausente, a acurácia visual foi 41,0%; nas 1.491 completas foi 65,5%. O modelo visual recebe pixels. Essa diferença pode refletir composição ou aquisição. O estrato acral tem quatro imagens e uma classe, insuficiente para uma conclusão isolada. [Estratos e denominadores](../reports/ml/referencia/subgroups_vision.csv)

## 19. Calibração

Medimos confiabilidade da classe mais provável, Log Loss e Brier multiclasse sem calibrar no teste. Brier é a média da soma dos sete erros quadráticos de probabilidade; Log Loss é a perda logarítmica média da classe publicada. Na visão, Log Loss foi 0,956 e Brier 0,458. Na árvore foram 2,005 e 0,452. Entre 389 imagens com escore máximo visual no intervalo 0,9–1,0, a confiança média foi 0,957 e a fração de acertos foi 0,933, com 26 erros. Calibração por faixa e discriminação respondem a perguntas diferentes. [Curva](../reports/ml/referencia/figures/calibracao.png) · [Contagens por faixa](../reports/ml/referencia/calibration_vision.csv)

## 20. Benchmarks computacionais

A execução de referência levou 158,52 s, com pico amostrado de 389,24 MiB de RSS do processo. A medição não inclui a instalação nem mede memória do sistema inteiro. A carga, verificação do recibo e divisão levaram 5,56 s. O extrator em CPU levou 85,90 s para 6.997 imagens de treino, 21,54 s para 1.488 de validação e 19,94 s para as 1.530 de teste. Com embeddings disponíveis, a cabeça visual produziu as probabilidades das 1.530 imagens em 0,0072 s. Esse último tempo exclui decodificação e extração. O ajuste final da cabeça visual levou 1,16 s e gerou 40.549 bytes, além do tronco ONNX. A árvore precisou de 0,016 s para o ajuste e seu artefato tem 13.300 bytes. [Tempos por lote de dados](../reports/ml/referencia/embeddings_benchmark.csv) · [Benchmarks por configuração](../reports/ml/referencia/validation.csv)

## 21. Comparação entre modelos

A visão ganhou 0,260 de Macro F1 absoluto sobre a árvore no teste, ao custo de processar pixels. A acurácia simples da árvore foi maior, mas seu recall foi zero em bcc, df e vasc. O visual apresenta diferença entre treino e validação (0,680 e 0,487 de Macro F1); ela é compatível com otimismo de treinamento e exige prudência. [Comparação detalhada](ml_comparacao_modelos.md)

## 22. Limitações

Uma semente, uma base, classificação retrospectiva, distribuição desigual, poucos grupos em classes raras e ausência de identidade de paciente. A inspeção de fontes e rótulos não substitui avaliação clínica. O modelo não foi validado em fotos de celular, atendimento ou população externa. [Limitações e equidade](ml_limitacoes.md)

## 23. Reprodutibilidade

O código registra o SHA de Git, seed, recibo dos dados, SHA dos modelos, partições e folds. O revisor reconstrói a matriz por tabulação independente, recalcula o Macro F1, verifica as transformações e compara as previsões com as de modelos recarregados. Uma segunda execução com dependências fixadas permite confrontar as probabilidades por imagem. [Guia](ml_guia_reproducao.md) · [Auditoria das execuções](../reports/ml/referencia/independent_review.json)

## 24. Integração com os demais módulos

As tabelas agregadas são CSV com cabeçalho. O teste tem seu próprio arquivo, separado das configurações de validação. Os índices privados possibilitam vincular imagens a resultados localmente. [Handoff da equipe](ml_handoff_equipe.md)

## 25. Conclusões

Neste particionamento, os pixels contêm informação adicional para a classificação experimental e o ganho se manifesta sobretudo no equilíbrio entre as classes. Mais da metade das observações mel ainda recebe outra classe no teste visual. Avaliação em outra fonte e em grupos de pacientes identificáveis para fins de particionamento seria necessária para investigar a transportabilidade do resultado.

## 26. Referências

Tschandl, Rosendahl e Kittler (2018), HAM10000. [Artigo](https://doi.org/10.1038/sdata.2018.161) · [Depósito v4](https://doi.org/10.7910/DVN/DBW86T) · [Revisão dos pares protegidos](https://doi.org/10.1038/s41597-025-04382-5)

Iandola et al., SqueezeNet, e distribuição pré-treinada pelo ONNX Model Zoo. [Artigo da arquitetura](https://arxiv.org/abs/1602.07360) · [Model card e licença](https://github.com/onnx/models/tree/c5cae0f1942c8d7727372c7b1f6b485aa39e4421/validated/vision/classification/squeezenet) · [Definições de métricas do Scikit-learn](https://scikit-learn.org/stable/modules/model_evaluation.html)

## 27. Apêndices técnicos

Macro F1 dá peso igual às sete classes, weighted F1 pondera pelo suporte e acurácia balanceada faz a média do recall das classes presentes. O código usa zero para F1 indefinido. AUC ROC e AP usam cada classe contra as demais. AP resume a curva precisão–recall pela soma das precisões ponderada pelos incrementos de recall. É reportada explicitamente como AP, com valor ausente quando não há positivos ou negativos suficientes. [Implementação de avaliação](../src/dermacheck/ml/evaluate.py) · [Registro das configurações](../reports/ml/referencia/validation.csv) · [Critérios de aceite](ml_aceite.md)
