# Aceite técnico do Módulo 3

## Evidências da Fase 2

| Verificação | Resultado observado |
|---|---|
| Referência e população | Os 67 testes anteriores passaram antes das modificações. Os oito artefatos históricos e o manifesto de 10.015 imagens estavam disponíveis. |
| Isolamento | Os três folds continham apenas grupos de treino. Os 35 vínculos protegidos permaneceram íntegros. O recibo da seleção precedeu as novas inferências histórica e externa. |
| Experimentos | Sete execuções com identificador, semente, fonte, commit, hiperparâmetros, tempo, memória, tamanho, métricas e hash. Duas arquiteturas, três intensidades de ponderação, vistas de treino e ajuste parcial em duas sementes. |
| Repetição | Sete conjuntos de probabilidades de validação idênticos em outro clone e venv com cache inicial vazio. Mesma configuração e SHA-256 da cabeça selecionada. |
| Inferência e recontagem | Sete modelos reabertos; reprodução a partir dos pixels em 14 imagens por modelo. Matrizes de validação, teste histórico e painel externo conferidas a partir dos escores individuais. |
| Testes locais | 84 aprovados, zero falhas, zero pulos. Ruff aprovado. A CI executa a parcela portável. |
| Generalização | 135 lesões, seis classes, origem Barcelona. A diferença de Macro F1 externo tem intervalo de 95% de −0,056 a +0,120. Independência entre pacientes e validade clínica permanecem em aberto. |

[Auditoria independente por código](../reports/ml/fase2_revisao/auditoria.json) · [Recibo dos testes](../reports/ml/fase2_revisao/testes.json) · [Relatório final](ml_otimizacao_fase2.md)

## Critérios da primeira rodada

| Critério | Estado | Evidência verificada |
|---|---|---|
| Dados carregados | Concluído | Recibo do Módulo 1, 10.015 imagens e hashes em preflight.json. |
| Variáveis auditadas | Concluído | Alvo original, três atributos permitidos, domínios e ausências. |
| Particionamento seguro | Concluído | Manifesto por imagem com seed 2026 e hash em selection.json. |
| Grupos disjuntos | Concluído | Recontagem de lesões e grupos sem sobreposição. Todos os 35 vínculos conhecidos verificados. |
| Baseline treinado | Concluído | Dummy por prior do treino, referência de cada família e validação na mesma partição. |
| Modelos comparados | Concluído | Quatro famílias tabulares e transferência visual congelada. |
| Hiperparâmetros otimizados | Concluído | 63 ajustes em três dobras de treino, com espaço e resultados completos em cv_results.csv. |
| Métricas calculadas | Concluído | Tabelas distintas de validação e teste. |
| Matrizes de confusão | Concluído | Matrizes por configuração em validação e por campeão em teste, com recontagem por tabulação independente. |
| Classes minoritárias avaliadas | Concluído | precision, recall, F1, AP, AUC e suporte por classe. |
| Explicabilidade implementada | Concluído | Permutação de três colunas e oclusão de duas regiões em amostra de validação. |
| Erros investigados | Concluído | FN por classe, análise dos erros de mel e contagens por faixa de confiança. |
| Possíveis vieses documentados | Concluído | Estratos por idade, sexo, localização, origem, ausência e triagem visual. |
| Desempenho computacional | Concluído | Tempos de busca, extração, ajuste, transformação, inferência e RSS em CPU. |
| Testes aprovados | Concluído | 67 testes locais aprovados, sem pulos ou falhas, incluindo 50 anteriores. |
| Modelos persistidos | Concluído | Oito pipelines locais, pesos ONNX oficiais, tamanhos e hashes. Reabertura e replay dos dois finalistas de teste. |
| Rastreabilidade | Concluído | run.json, validation.csv, selection.json, manifestos privados e hashes. |
| Reprodutibilidade | Concluído | Dois treinamentos em clones e venv distintos, sem cache inicial compartilhado. Mesmas divisões, escolhas e escores individuais de teste. Os arquivos do Módulo 1 da réplica vieram de uma reconstrução local anterior, verificada pelo recibo. |
| Relatório técnico | Concluído | ml_relatorio_tecnico.md e tabelas de origem. |
| Relatório individual | Concluído | ml_relatorio_contribuicao.md distingue responsabilidade de execução automatizada. |
| Integração com equipe | Concluído | Guia para BI, explicabilidade, leitura e reconstrução dos modelos locais. |
| GitHub na branch autorizada | Concluído | feature/machine-learning no repositório privado. |
| Limitações científicas | Concluído | Limitações de paciente, fototipo, seleção, prevalência, domínio, calibração e amostra de teste documentadas. |

[Verificações independentes](../reports/ml/referencia/independent_review.json) · [Casos executados](../reports/ml/referencia/tests.json) · [Relatório técnico](ml_relatorio_tecnico.md)

A validação técnica é automatizada. A equipe ainda deve fazer revisão humana do PR e homologar o uso acadêmico dos resultados. A publicação dos modelos individuais não faz parte da distribuição Git.
