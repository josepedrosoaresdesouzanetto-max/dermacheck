# Onde os classificadores erraram

A análise usada para desenvolver a Fase 2 partiu das 1.488 imagens de **validação**, reunidas em 1.117 grupos técnicos. Reabrimos os classificadores históricos, reconstruímos os escores e reproduzimos o Macro F1 publicado. A árvore tabular alcançou 0,203. Ela acertou 967 de 1.005 imagens nv e 13 de 164 mel, com recall zero para bcc, df e vasc. A maior parte dos mel da árvore foi classificada como nv (110) ou bkl (41). O SqueezeNet alcançou 0,487 de Macro F1 e recuperou exemplos das sete classes. [Auditoria da referência](../reports/ml/fase2_auditoria/baseline.json) · [Matriz tabular](../reports/ml/fase2_auditoria/tabular_matrix.csv)

## De onde vêm os erros de melanoma

| Validação | mel corretos | Falsos negativos | mel → nv | mel → bkl | nv → mel | bkl → mel | Falsos positivos totais |
|---|---:|---:|---:|---:|---:|---:|---:|
| SqueezeNet | 77 | 87 | 30 | 26 | 118 | 19 | 146 |
| MobileNet selecionada | 75 | 89 | 42 | 26 | 72 | 35 | 119 |

A MobileNet elevou a precisão de mel de 34,5% para 38,7% e o F1 de 0,398 para 0,419. Parte desse ganho veio de 46 imagens nv a menos classificadas como mel. Na direção inversa, 12 melanomas a mais passaram para nv. O desempenho depende da população observada. Na validação, nv responde por 67,5% das imagens e, por si só, origina mais falsos positivos de mel do que qualquer outra classe. [Matriz original](../reports/ml/fase2_auditoria/vision_matrix.csv) · [Matriz selecionada](../reports/ml/fase2/mobile-sqrt_matrix.csv)

| Subcoleção na validação | Imagens | mel | mel corretos, SqueezeNet | mel corretos, MobileNet |
|---|---:|---:|---:|---:|
| Rosendahl | 331 | 50 | 17 | 14 |
| ViDIR Modern | 519 | 101 | 52 | 57 |
| ViDIR MoleMax | 574 | 2 | 0 | 0 |
| Vienna Dias | 64 | 11 | 8 | 4 |

Rosendahl e ViDIR Modern concentram 151 dos 164 melanomas. Na MoleMax, a acurácia global do SqueezeNet chegou a 93,9%, com zero acertos nos dois mel. Ao comparar origens, a mistura diagnóstica varia junto com as condições de aquisição. Não é possível atribuir essas diferenças ao aparelho ou à população de pacientes isoladamente. [Estratos originais](../reports/ml/fase2_auditoria/vision_mel_strata.csv) · [Estratos do modelo selecionado](../reports/ml/fase2/mobile-sqrt_mel_strata.csv)

## Idade, sexo, localização e qualidade técnica

No SqueezeNet, o recall de mel foi de 30/72 no sexo feminino registrado e 47/92 no masculino. Foram 27/60 na faixa 30–59 anos e 50/101 em 60 anos ou mais. Houve um único mel até 29 anos e dois sem idade. Por localização, foram 28/56 no dorso, 7/21 na face e 3/9 no pé. Esses números descrevem a amostra. Falta identificação de paciente e fototipo para testar representatividade ou equidade entre pessoas.

Das 74 imagens com sinalização técnica, sete eram mel. O SqueezeNet acertou três e a MobileNet cinco. Entre as 1.414 sem sinalização, acertaram 74/157 e 70/157. As bandeiras de borda escura atingiram apenas quatro melanomas; as de baixa nitidez, alta luminosidade e traço linear não atingiram nenhum mel nessa partição. Os dados são insuficientes para estimar um efeito isolado desses artefatos. Todas as imagens permaneceram na avaliação interna. [Sinalizações e denominadores](../reports/ml/fase2_auditoria/vision_mel_strata.csv)

## Confiança e sensibilidade ao enquadramento

Na faixa de confiança máxima de 0,9 a 1,0, o SqueezeNet errou 21/344 e a MobileNet 17/521. A calibração específica de mel conta outra história. No décimo superior do escore de mel, o SqueezeNet atribuiu 0,705 em média e a frequência observada foi 0,403. Na MobileNet calibrada, foram 0,652 e 0,450. A calibração escalar melhorou ligeiramente o Log Loss global da MobileNet, mas a sobrestimação de mel no topo persiste. [Curvas de validação](../reports/ml/fase2_robustez/calibracao.png) · [Decis de mel](../reports/ml/fase2/mobile-sqrt_mel_calibration.csv)

Um ensaio posterior ao congelamento aplicou uma máscara neutra da mesma área ao centro e ao canto em 56 imagens de validação, oito por classe. Entre os oito mel, a decisão do SqueezeNet mudou em 8/8 nas duas regiões. Na MobileNet mudou em 3/8 ao centro e 2/8 no canto. Máscaras ocultam informação e introduzem uma borda artificial. O ensaio mede sensibilidade à perturbação, sem localizar a lesão ou explicar a decisão de um especialista. [Oclusões por classe e região](../reports/ml/fase2_robustez/occlusion.csv)

## Critério de decisão

Na MobileNet, multiplicar o escore de mel por 1,15 apenas para a decisão elevou o recall de 45,7% para 50,6% e levou o Macro F1 de 0,534 a 0,525. Com fator 1,30, o recall chegou a 53,7% e a precisão caiu a 37,3%. O classificador entregue usa argmax e fator 1,00, como previa o protocolo. Os falsos positivos e negativos aqui significam divergências em relação ao rótulo publicado. [Análise de sensibilidade](../reports/ml/fase2/decision_sensitivity.csv)
