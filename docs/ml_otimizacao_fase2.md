# DermaCheck · Otimização experimental da Fase 2

A MobileNetV3 Small congelada com regressão logística e ponderação pela raiz do inverso da frequência foi selecionada para os próximos experimentos educacionais. Nas 1.488 imagens de validação, o Macro F1 passou de **0,487 para 0,534**, enquanto a acurácia balanceada caiu de **57,2% para 53,4%**. A principal mudança foi reduzir falsos positivos e recuperar mais nv. A escolha favorece o equilíbrio entre precisão e recall medido pelo F1. Ela não sustentaria uma alegação de melhora uniforme na recuperação das classes.

| Comparação | Imagens | Macro F1 original → selecionado | Diferença e IC 95% pareado | Acurácia balanceada | Acertos mel |
|---|---:|---:|---:|---:|---:|
| Validação interna, usada na seleção | 1.488 | 0,487 → 0,534 | +0,047 [+0,001; +0,095] | 57,2% → 53,4% | 77 → 75 de 164 |
| Teste histórico, exploratório | 1.530 | 0,472 → 0,509 | +0,037 [−0,013; +0,082] | 58,0% → 51,7% | 81 → 82 de 164 |
| Barcelona, seis classes presentes | 135 | 0,332 → 0,359 | +0,027 [−0,056; +0,120] | 33,3% → 37,3% | 2 → 7 de 22 |

As comparações são pareadas dentro de cada linha. Em HAM, o bootstrap sorteia grupos técnicos, com 500 réplicas. Em Barcelona, sorteia lesões dentro de cada uma das seis classes, com 1.000 réplicas. O intervalo de validação é condicional ao particionamento e à seleção entre candidatas. O limite inferior está próximo de zero. Os dois intervalos posteriores ao congelamento abrangem zero. [Decisão congelada](../reports/ml/fase2/freeze.json) · [Avaliação histórica e externa](../reports/ml/fase2_avaliacao/evaluation.json) · [Auditoria dos cálculos](../reports/ml/fase2_revisao/auditoria.json)

## Hipóteses e decisão

A referência histórica tem 512 atributos congelados e uma cabeça que atribui peso inverso à frequência. Na validação ela produziu 146 falsos positivos e 87 falsos negativos para mel. Testamos se outro extrator compacto melhoraria a separação entre classes, se a ponderação integral prejudicava a precisão, e se novas vistas ou o ajuste das últimas camadas acrescentariam informação. As cinco configurações congeladas usaram os três folds agrupados do treino, sempre ajustando a escala e os pesos só na parcela de ajuste. Na MobileNet selecionada, os Macro F1 das dobras foram 0,515, 0,492 e 0,528. Oito modelos históricos continuaram disponíveis localmente.

Com a mesma ponderação integral, trocar de arquitetura levou a 0,482. Reduzir a intensidade da ponderação na MobileNet levou a 0,534. A segunda vista de treino levou a 0,524. O ajuste fino chegou a 0,527 e 0,557 nas sementes 2026 e 2027. A semente 2027 havia sido reservada para medir estabilidade; o limite inferior da diferença na semente primária ficou em −0,002. O classificador congelado satisfez o critério de promoção anunciado antes dos resultados. Os modelos parciais, os checkpoints finais e a referência anterior permanecem disponíveis para auditoria local. [Protocolo](ml_protocolo_fase2.md) · [Todas as configurações e custos](ml_comparacao_arquiteturas.md) · [Registro dos sete experimentos](../reports/ml/fase2/experiments.csv)

## O que mudou por classe

| Classe | Suporte validação | Precisão original → nova | Recall original → novo | F1 original → novo |
|---|---:|---:|---:|---:|
| akiec | 43 | 27,4% → 34,4% | 53,5% → 48,8% | 0,362 → 0,404 |
| bcc | 75 | 41,9% → 58,8% | 69,3% → 66,7% | 0,523 → 0,625 |
| bkl | 163 | 44,8% → 54,4% | 52,8% → 53,4% | 0,485 → 0,539 |
| df | 18 | 14,9% → 25,0% | 38,9% → 22,2% | 0,215 → 0,235 |
| mel | 164 | 34,5% → 38,7% | 47,0% → 45,7% | 0,398 → 0,419 |
| nv | 1.005 | 93,3% → 91,3% | 73,8% → 87,2% | 0,824 → 0,892 |
| vasc | 20 | 56,5% → 83,3% | 65,0% → 50,0% | 0,605 → 0,625 |

O F1 aumentou nas sete classes da validação, mas o recall caiu em cinco. Em mel, os falsos positivos caíram de 146 para 119 e os falsos negativos subiram de 87 para 89. A acurácia global subiu de 67,2% para 75,5%. Em Barcelona, o resultado df passou de cinco para um acerto. Os suportes pequenos aumentam a incerteza. [Análise de erros, subcoleções e enquadramento](ml_analise_erros_avancada.md) · [Classes da solução selecionada](../reports/ml/fase2/mobile-sqrt_class.csv)

## Calibração

A temperatura escalar foi estimada em previsões fora da amostra no treino. Para a solução selecionada, T=0,98370 reduziu o Log Loss de 0,67118 para 0,67037 e o Brier multiclasse de 0,33779 para 0,33750 na validação. O SqueezeNet histórico tinha 0,90217 e 0,44810. A maior parte da diferença entre soluções já existia antes de calibrar. A ordem das sete probabilidades permanece igual com temperatura positiva. A análise de fatores de decisão de mel quantificou o compromisso com as demais classes. O artefato entrega escores para pesquisa retrospectiva. [Curvas](../reports/ml/fase2_robustez/calibracao.png) · [Análise dos fatores para mel](../reports/ml/fase2/decision_sensitivity.csv)

## Tempo, memória e inferência

Executamos em Windows com Ryzen 5 5600X e quatro threads do PyTorch. A Radeon RX 6700 XT estava instalada. O runtime usado foi CPU, com CUDA indisponível. O consumo de memória de GPU é inaplicável. A extração histórica SqueezeNet das 6.997 imagens levou 85,90 s. Nesta rodada a MobileNet levou 58,02 s para os originais de treino, 11,98 s para a validação e 99,65 s para a vista aumentada. Esses tempos vieram de sessões diferentes. Na comparação controlada da MobileNet sobre as mesmas 96 imagens, os lotes de 1, 16 e 32 levaram 1,34 s, 0,81 s e 0,80 s. A leitura do cache de treino, incluindo a verificação SHA-256, levou 0,20 s. [Benchmark de extração](../reports/ml/fase2_custo/extraction.json)

O cache retém mapas espaciais e vetores finais, permitindo reutilizar o prefixo congelado no ajuste parcial. O arquivo das vistas originais do treino ocupa 147.777.130 bytes. A leitura percorre os ZIPs com um único leitor e mantém um lote de tensores por vez durante a inferência, sem processos de carregamento adicionais. O pico amostrado na construção do cache chegou a 1.055 MiB; no experimento selecionado, a 829 MiB. O desenvolvimento com atributos preparados durou 182,31 s na execução registrada, incluindo espera pelo cache. A réplica com extração própria levou 372,52 s. Os intervalos medidos se sobrepõem na primeira sessão e não devem ser somados.

| Inferência de ponta a ponta no CPU | SqueezeNet original | MobileNet selecionada |
|---|---:|---:|
| Carregar modelo local e verificar pesos | 0,059 s | 0,071 s |
| Uma imagem, mediana / P95 em 96 imagens | 9,31 / 10,63 ms | 11,37 / 14,65 ms |
| Lote de 32, custo médio por imagem | 11,11 ms | 8,31 ms |
| Tamanho dos pesos do tronco | 4,96 MB | 10,31 MB |

O novo caminho foi mais rápido em lote e mais lento para uma imagem isolada. As medidas incluem leitura do ZIP, decodificação, transformação, rede e cabeça. São medidas de processo em uma máquina compartilhada, sujeitas à carga do sistema. [Medições por modelo](../reports/ml/fase2_avaliacao/evaluation.json)

## Auditoria e limites de uso

O manifesto de 10.015 imagens e 7.450 grupos manteve 6.997 imagens no treino, 1.488 na validação e 1.530 no teste. Todos os 35 vínculos protegidos ficaram dentro da partição esperada. O revisor reconstruiu as matrizes a partir das probabilidades, recalculou o Macro F1, conferiu os três folds e reabriu as sete configurações para inferência a partir dos pixels. A réplica teve outro clone, outro ambiente Python e cache inicial vazio. A conclusão abrange esta implementação e as unidades identificáveis na base.

O painel de Barcelona trouxe evidência de mudança de domínio. A seleção por hash e a exclusão conservadora de candidatos perceptuais deixaram 135 de 237 lesões e seis classes. O Macro F1 externo tem um denominador diferente do interno. Faltam identidade verificável de paciente, fototipo, avaliação externa das sete classes e validação prospectiva. A calibração observada e os erros em mel e df impedem interpretar os escores como risco individual. [Validação externa](ml_validacao_externa.md) · [Guia de reprodução](ml_guia_reproducao.md) · [Aceite técnico](ml_aceite.md)

A investigação e o protocolo estão em `5e337e1`, o extrator e cache em `c0dd242`, o treinamento e a seleção em `fe1e828` e a avaliação externa, inferência e testes em `8a6d6a1`. O histórico do Módulo 1 e da primeira rodada continua acessível no Git. [PR nº 1](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/1)
