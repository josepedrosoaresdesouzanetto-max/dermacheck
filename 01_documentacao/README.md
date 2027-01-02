# Documentos do DermaCheck

## B04 a B07

O [documento integrado](entregas_cartoes_B04_B07.docx) registra os critérios de análise. O [PDF da equipe](B04%20A%20B07%20RAILA%20CORRIGIDO.pdf) preserva a versão anterior. Na página 1, a subtração dos percentuais já arredondados resulta em 5,03 pontos percentuais. Para reproduzir a diferença, calcule 100 × (21.161/42.395 − 10.911/24.314) e arredonde no fim. O resultado é **5,04 pontos percentuais**.

As 24.314 unidades com alvo consensual excluem nove grupos conflitantes das 24.323 unidades acadêmicas. Essa contagem inclui agrupamentos técnicos. Para análises por lesão documentada, use as 19.874 lesões do [contrato multibase](../docs/contrato_multibase.md).

## B15 a B17

O [relatório de Engenharia de Dados](../ENTREGA_FINAL_PEDRO_B15_B16_B17/01_Relatorio_Final/Relatorio.pdf) reúne as comparações por fonte e por biópsia.

## B18 a B21

Leia o [relatório técnico](Relatorio_DermaCheck_B18_B21-1.pdf) com o [notebook](../notebooks/B18-B21.ipynb). B18 e B19 usam unidades acadêmicas pela primeira ocorrência. B20 considera apenas respostas conhecidas da PAD-UFES-20 para cada fator. No B21, o escore de sete pontos tem 987 observações válidas na planilha de características. A sensibilidade é 246/294 (83,67%) e a especificidade é 574/693 (82,83%). Esse escore difere das versões de triagem por imagem comparadas no B26.

## B28

O [CSV do ranking](../docs/ranking_B28.csv) contém numeradores, denominadores, razões de chances e intervalos disponíveis. A tabela abaixo preserva as observações da aba de entrega sobre os dois recortes diagnósticos e as perguntas propostas. Os percentuais descrevem diagnósticos malignos ou pré-malignos na amostra. As sugestões de perguntas refletem a versão da planilha e podem diferir das prioridades do CSV.

| Fator | Com | Sem | n | Comparação dos recortes | Perguntar no aplicativo? | Observação original |
|---|---:|---:|---:|---|---|---|
| Coceira | 93,6% | 52,1% | 1885 | Mesmo sentido nos 2 recortes | Sim, como alerta | Só uma base. PAD; OR no treino (n=1343), ajustada por idade e região. |
| Idade 60 anos ou mais | 65,0% | 26,3% | 18768 | Mesmo sentido nos 2 recortes | Sim | Base limpa; OR do B22, com base de origem. |
| Cabeça e pescoço (vs. outras) | 68,9% | 37,9% | 19562 | Mesmo sentido; fraco em carcinomas | Sim (local) | Base limpa; OR do B22, com base de origem. |
| Sangramento | 98,5% | 71,6% | 1885 | Não: inverte em melanoma x nevo | Sim, como alerta | Frágil: 7 benignas. PAD; OR no treino (n=1341), ajustada por idade e região. |
| Dor | 98,0% | 74,4% | 1883 | Não: inverte em melanoma x nevo | Sim, como alerta | Frágil: 6 benignas. PAD; OR no treino (n=1340), ajustada por idade e região. |
| Crescimento | 69,2% | 80,2% | 1504 | Não: inverte entre recortes | Sim, sem reduzir o alerta | Ambígua. PAD; OR no treino (n=1066), ajustada por idade e região. |
| Sexo masculino | 47,5% | 39,2% | 19085 | Mesmo sentido nos 2 recortes | Sim (cadastro) | Base limpa; OR do B22. Efeito pequeno. |
| Mudança de aspecto | 82,6% | 74,6% | 1510 | Mesmo sentido nos 2 recortes | Sim, como alerta | 23 benignas. PAD; OR no treino (n=1071), ajustada por idade e região. |
| Usa agrotóxico | 96,1% | 88,8% | 1179 | Mesmo sentido, fraco em carcinomas | Não como fator | Viés de preenchimento. PAD; OR no treino (n=842), ajustada por idade e região. |
| Tabagismo | 97,4% | 90,8% | 1179 | Mesmo sentido, quase nulo em carcinomas | Não como fator | Frágil: 4 benignas. PAD; OR no treino (n=842), ajustada por idade e região. |
| Histórico de câncer de pele | 92,1% | 91,4% | 1179 | Não: nulo ou invertido | Sim, por razão clínica | Não discrimina aqui. PAD; OR no treino (n=842), ajustada por idade e região. |

Na coluna de observações, “base limpa” é a expressão da planilha. Para idade, sexo e região, o ranking segue a primeira foto por lesão documentada. Consulte as [regras de reprodução](../docs/alinhamento_entrega.md#regras-comuns) antes de comparar com os resultados por consenso. Mantenha as planilhas com registros individuais no ambiente autorizado.
