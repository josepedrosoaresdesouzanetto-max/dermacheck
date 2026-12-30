# Avaliação em uma fonte externa de dermatoscopia

A avaliação usou um painel do Hospital Clínic de Barcelona, selecionado independentemente dos escores dos classificadores. A MobileNet congelada acertou **52 das 135 lesões**; o SqueezeNet original acertou **46**. A diferença de Macro F1 nas seis classes representadas foi +0,027. O intervalo pareado de 95%, com 1.000 reamostragens de lesões dentro de cada classe, foi de −0,056 a +0,120. A evidência é compatível com vantagem ou desvantagem na fonte externa. [Avaliação após congelamento](../reports/ml/fase2_avaliacao/evaluation.json) · [Recontagem](../reports/ml/fase2_revisao/auditoria.json)

## Origem e elegibilidade

O ISIC 2019 reúne dados de Barcelona, HAM10000 e MSK. A seleção partiu dos dois CSV oficiais de treino do desafio, com 25.331 imagens. Para este trabalho eles servem exclusivamente como fonte externa de avaliação. O filtro exigiu ID de lesão com prefixo BCN, atribuição individual ao Hospital Clínic de Barcelona, imagem pública dermatoscópica e licença CC BY-NC. O material da HAM10000 vem de Viena e da Austrália. Cada imagem selecionada em Barcelona tinha 1.024 × 1.024 pixels. O conjunto completo do desafio inclui a própria base de desenvolvimento e seria inadequado como teste externo. [Dados, licença e atribuições do ISIC](https://challenge.isic-archive.com/data/#2019) · [Descrição primária da coorte BCN20000](https://arxiv.org/abs/1908.02288) · [Descrição da HAM10000](https://doi.org/10.1038/sdata.2018.161)

A ordenação por SHA-256, com sal fixo, definiu até 40 lesões por classe e uma imagem por lesão. Entraram BCC, BKL, DF, MEL, NV e VASC. AK e SCC permaneceram fora do painel porque esses códigos não reconstituem a classe composta akiec da HAM. O modelo manteve as sete saídas. Uma decisão akiec conta como erro para toda imagem do painel. Como as classes foram amostradas por cotas, precisão, F1 e acurácia dependem dessa composição e não estimam o desempenho sob prevalência de atendimento. [Protocolo anterior à seleção](ml_protocolo_fase2.md)

## Sobreposição e integridade dos arquivos

Das 237 lesões candidatas, nenhuma coincidiu com a HAM10000 por ID de imagem, SHA-256 do arquivo ou SHA-256 dos pixels decodificados. A triagem por dHash de 64 bits comparou oito orientações com as 10.015 imagens HAM e com as demais imagens do painel. Pelo critério conservador de distância até seis bits, 61 candidatos tiveram vizinho na HAM, 62 tiveram vizinho no próprio painel e 21 atenderam aos dois critérios. Os 102 candidatos sinalizados ficaram fora do cálculo principal. Similaridade por dHash também ocorre em lesões diferentes. Excluir 43,0% pode alterar a dificuldade do painel e a composição visual. Os originais e o registro da triagem foram preservados. Alterações de recorte, ampliação e iluminação podem escapar à busca.

Nos 237 registros, o tamanho informado no catálogo da API diferiu do tamanho do JPEG entregue pelo armazenamento oficial. Verificamos o comprimento HTTP, o ETag de conteúdo do objeto S3, a decodificação, as dimensões da ficha e o SHA-256 local. Os CSV de origem e o manifesto final também têm SHA-256 fixado. Não houve identificador público de paciente nos 237 registros. Assim, a auditoria sustenta separação por origem, pelos identificadores observáveis e pela triagem visual aplicada. A independência entre pessoas permanece desconhecida. [Recibo de seleção](../reports/ml/fase2_bcn/screen.json) · [Implementação da triagem](../src/dermacheck/ml/phase2_external.py)

## Resultados por classe

| Classe | Candidatas | Avaliadas | Acertos SqueezeNet | Acertos MobileNet | Recall MobileNet |
|---|---:|---:|---:|---:|---:|
| bcc | 40 | 27 | 9 | 9 | 33,3% |
| bkl | 40 | 20 | 11 | 13 | 65,0% |
| df | 40 | 18 | 5 | 1 | 5,6% |
| mel | 40 | 22 | 2 | 7 | 31,8% |
| nv | 40 | 27 | 15 | 16 | 59,3% |
| vasc | 37 | 21 | 4 | 6 | 28,6% |

O SqueezeNet obteve Macro F1 de 0,332 e recall médio de 33,3%. A MobileNet alcançou 0,359 e 37,3%. A saída akiec foi escolhida dez e cinco vezes, respectivamente. Dos 22 melanomas da coorte, a MobileNet classificou dez como bkl, três como nv, um como bcc e um como akiec. Para df acertou apenas uma de 18 lesões. A avaliação externa ocorreu após o congelamento e não gerou ajuste de arquitetura, limiar, pesos ou temperatura. Permanecem pendentes uma avaliação externa das sete classes, identificação de pacientes e estimativas sob uma distribuição de uso definida. [Matriz selecionada](../reports/ml/fase2_avaliacao/selected_bcn_matrix.csv) · [Precisão e recall por classe](../reports/ml/fase2_avaliacao/selected_bcn_class.csv)
