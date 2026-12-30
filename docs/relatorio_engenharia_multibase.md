# Engenharia multibase do DermaCheck

A revisão 1.1 recompôs 21.436 nomes diagnósticos por unidade e verificou a divergência do XLSX central. A matriz da homologação registra os itens específicos do checklist oficial que ainda exigem atuação da equipe, inclusive B16. As seções abaixo preservam as evidências históricas da revisão 1.0. [Parecer vigente](auditoria_independente_final_modulo1.md)

## Resultado e contexto

A pergunta acadêmica é quais características do paciente e da lesão estão associadas à classificação de malignidade entre as lesões observadas. O pacote sustenta comparações retrospectivas por fonte, modalidade e método de confirmação. Uma análise com uma linha por imagem daria mais peso às lesões fotografadas várias vezes. Uma análise com uma linha por paciente apagaria lesões diferentes da mesma pessoa no PAD.

A contagem independente confirmou **42.395 imagens referenciadas**, **24.323 unidades pela convenção da planilha** e **oito classes**. A decomposição das unidades é decisiva. Em 2.365 grupos Fitzpatrick17k a chave representa quase duplicatas. Em outros 2.084 grupos ISIC 2019 o próprio ID de imagem identifica o grupo. A base EDA conservadora contém as outras **19.874 unidades**, com 8.751 alvos positivos. A identificação segue os metadados distribuídos pelo curso. O total biológico de lesões distintas entre instituições permanece desconhecido.

## Fonte e inventário

O professor distribuiu documentos, metadados, planilhas, notebooks, backlog e scripts. A versão do LEIA-ME é 10/10/2026; a documentação descreve uma fotografia dos dados de 09/10/2026. A data no nome da exportação do Drive identifica o empacotamento posterior. A distribuição não contém os pixels das 42.395 imagens. O ZIP local tem 16.046.133 bytes, SHA-256 `71b75be6d88ea8aac8044fa924940f7bd5a544e73ef1d18ae784f9595a74b3e4`. Seus 56 arquivos totalizam 50.235.777 bytes após descompressão. A conferência leu o CRC de cada membro, comparou seu SHA-256 com a cópia extraída e verificou os contêineres Office. O inventário lista caminho relativo, tamanho, data no ZIP, hash, colunas e contagens das tabelas, abas das planilhas e número de células dos notebooks. [Inventário completo](../reports/multibase/inventario.json)

| Entrada em 02_dados | Grão e uso | Linhas |
|---|---|---:|
| 00_base_unica | Uma imagem com fatores, controles e respostas históricas | 42.395 |
| 00_dicionario_de_dados | Definição de coluna por arquivo | 180 |
| 01_catalogo_imagens | Uma imagem e sua partição acadêmica | 42.395 |
| 02_predicoes_teste | Imagem × modelo com predição fornecida | 12.419 |
| 03_historico_treino | Época registrada em uma execução | 121 |
| 04_metricas_por_versao | Versão e recorte de avaliação | 33 |
| 05_auditoria_fototipo | Modelo, conjunto e grupo de fototipo | 8 |
| 06_base_caracteristicas_lesao | Lesão PAD ou caso Derm7pt com detalhes | 2.902 |

Os oito CSVs alternativos em 03_planilhas_excel foram reconciliados célula a célula após interpretar separador e decimal. As quatro planilhas formatadas foram comparadas pelos IDs e respectivas multiplicidades nas abas centrais. Esse teste não certifica fórmulas e gráficos das outras abas. Os cinco DOCX, dois notebooks, planilha de sprints, descrições e checklists orientaram a seleção de campos e grãos. Os notebooks e geradores foram tratados como documentos. O gerador de base única usa caminhos absolutos de outra máquina e copia um CSV para a área original. A nova implementação lê a distribuição pronta. [Reconciliação dos arquivos](../reports/multibase/reconciliacao.json)

## Fontes, modalidades e cobertura

| Fonte no recorte do curso | Imagens | Grupos de partição | Unidades acadêmicas | Modalidade | Referência e licença declaradas pelo curso |
|---|---:|---:|---:|---|---|
| HAM10000 | 10.015 | 7.470 | 7.470 | Dermatoscopia | Tschandl et al., 2018 · CC BY-NC 4.0 |
| ISIC 2019 | 15.316 | 6.461 | 6.461 | Dermatoscopia | ISIC Challenge 2019 e BCN20000 · CC BY-NC |
| MILK10k | 10.306 | 5.153 | 5.153 | 5.153 clínicas e 5.153 dermatoscopias | MILK study team, ISIC Archive · CC BY-NC |
| PAD-UFES-20 | 2.298 | 1.373 | 1.891 | Clínica de celular | Pacheco et al., 2020 · CC BY 4.0 |
| Derm7pt | 1.966 | 983 | 983 | 983 clínicas e 983 dermatoscopias | Kawahara et al., 2019 · termos dos autores para pesquisa |
| Fitzpatrick17k | 2.494 | 2.365 | 2.365 grupos técnicos | Clínica | Groh et al., 2021 · CC BY-NC-SA 3.0 segundo o pacote |

O PAD é a única fonte que permite contar pessoas no material usado, com **1.373 IDs de paciente**. Nas demais fontes a cobertura desse identificador é desconhecida. As contagens são do recorte acadêmico, não do tamanho das coleções públicas completas. Há metadados originais de 10.015 imagens HAM, 10.480 MILK, 2.298 PAD e 1.011 casos Derm7pt. No MILK, 174 imagens do arquivo de origem ficaram fora do catálogo. O pacote não oferece metadados brutos equivalentes para recuperar os diagnósticos anteriores à harmonização do ISIC 2019 e Fitzpatrick17k. As licenças na tabela descrevem as indicações dos documentos acadêmicos. Somente código, relatórios e resumos agregados seguem para o Git.

| Fonte | Idade utilizável | Sexo padronizado | Região corporal | Fototipo | Método de confirmação |
|---|---:|---:|---:|---:|---:|
| HAM10000 | 9.919 | 9.958 | 9.781 | 0 | 10.015 |
| ISIC 2019 | 14.919 | 14.979 | 14.371 | 0 | 0 |
| MILK10k | 10.268 | 10.306 | 10.246 | 0 | 10.306 |
| PAD-UFES-20 | 2.298 | 1.494 | 2.298 | 1.494 | 2.298 |
| Derm7pt | 0 | 1.966 | 1.966 | 0 | 0 |
| Fitzpatrick17k | 0 | 0 | 0 | 2.393 | 0 |

Denominador de cada célula acima é o total de imagens da fonte. O relatório por coluna, base e classe distingue nulos de marcadores textuais de desconhecimento. Em particular, a disponibilidade de fototipo e idade varia com a origem. Uma comparação restrita a registros completos muda a população estudada. [Ausências](../reports/multibase/ausencias.csv) · [Classes e modalidades por fonte](../reports/multibase/classes.csv)

## Auditoria e tratamento

- **Chaves.** A chave primária de imagem é base + id_imagem. Foram encontradas zero linhas inteiramente repetidas e zero ocorrências adicionais de id_imagem entre fontes. IDs diferentes ainda podem apontar para vistas da mesma lesão. A ausência de pixels no pacote limita a detecção de sobreposição visual entre coleções.
- **PAD.** Usar o grupo do catálogo como lesão teria reduzido 1.891 lesões a 1.373 pacientes. A integração verifica o paciente no CSV bruto e reconstrói a lesão pelo par paciente + número da lesão. A revisão SQL chega ao mesmo resultado retirando o sufixo da foto. O vínculo de paciente continua disponível para estratificação.
- **Conflitos.** Entre registros da mesma unidade, um único valor conhecido é propagado. Dois ou mais valores conhecidos diferentes geram nulo na coluna consolidada e entrada no registro de conflitos. As observações originais continuam no produto por imagem. Foram registrados 79 conflitos campo × unidade. No Fitzpatrick17k, 13 diagnósticos, nove alvos e 33 fototipos apresentaram divergência. No ISIC 2019 foram 15 idades, seis faixas etárias, duas regiões e um sexo. Não houve arbitragem clínica.
- **Idade e sexo.** As 90 idades zero permanecem na coluna original. O pipeline verifica a regra do professor que retém idades estritamente positivas em idade_valida. Sexo masculino/feminino vem dos valores male/female sem distinção de caixa. Ausência não é imputada. As equivalências observadas de idade, sexo e região são exportadas com frequência. [De-para de sexo](../reports/multibase/sexo.csv) · [Idade](../reports/multibase/idade.csv) · [Localização](mapeamento_localizacao.md)
- **Diagnósticos.** As sete classes HAM foram conferidas no arquivo bruto da HAM. A categoria scc é a oitava classe da convenção acadêmica. O alvo maligno segue exatamente a codificação publicada, inclusive akiec. A equipe deve explicitar essa convenção ao discutir o significado clínico de uma proporção. [Mapeamento de classes](mapeamento_classes.md)
- **Junções.** As predições são únicas por fonte, modelo e imagem. Conferimos se cada uma aponta para teste e reproduz classe prevista, escore e encaminhamento da tabela central. Os detalhes de lesão são únicos na chave composta. Vinte e oito casos Derm7pt existem apenas na tabela ampliada de características. Permanecem em arquivo de reconciliação próprio. A integração preserva os 42.395 registros do catálogo.
- **Partições.** Nenhum grupo de partição original cruza treino, validação e teste dentro de sua fonte. A regra acadêmica deixou **seis dos 35 pares HAM protegidos** em partições diferentes. O produto ML conserva a partição original, acrescenta o grupo técnico da engenharia HAM e deixa particao_ml vazia nas 12 unidades dos seis componentes afetados. Os dados permanecem disponíveis para auditoria. No Derm7pt, 616 dos 983 casos diferem entre a partição acadêmica e a oficial; ambas são preservadas. [Verificação de vínculos](../reports/multibase/particao_auditada.json) · [Revisão independente](../reports/multibase/revisao.json)

## Questionário, biópsia e viés de seleção

No PAD, 1.179 lesões têm as cinco respostas de hábitos e histórico, com 1.081 alvos positivos (91,7%). Entre as 712 sem essas respostas, há 396 positivos (55,6%). Esses grupos também diferem na disponibilidade de fototipo e diâmetro. A ausência dos cinco campos não implica ausência dos sintomas. Entre as 1.179 com histórico, por exemplo, faltam 387 respostas sobre crescimento e 381 sobre mudança. Isso documenta associação entre preenchimento e composição da amostra; o mecanismo de ausência e causas das diferenças permanecem desconhecidos. [Questionário por sexo, idade e alvo](../reports/multibase/questionario_pad.csv) · [Cobertura por sintoma](../reports/multibase/estratos/b14_cobertura.csv)

Pela convenção ampla da planilha, há **10.911 positivos entre 24.314 alvos conhecidos**, além de nove conflitos. O recorte com biópsia informada reúne **5.873 positivos entre 9.074 unidades** e restringe a comparação a HAM, MILK e PAD. No conjunto conservador de 19.874 unidades, a composição por base também muda quando exigimos confirmação. Essas proporções descrevem coleções selecionadas para pesquisa. Prevalência populacional e risco individual exigiriam desenho e denominador próprios. [Geral × origem × biópsia](../reports/multibase/estratos/b17_seis_fontes.csv)

## Compatibilidade, testes e reprodução

| Aspecto | Engenharia HAM anterior | Contrato multibase 1.0 |
|---|---|---|
| Fonte e grão | ZIPs de imagens, 10.015 observações, 7.470 IDs de lesão | Metadados das seis fontes, grãos explícitos e chaves por origem |
| Alvo | Sete classes publicadas da HAM | Oito classes documentadas e maligno acadêmico |
| Partição | 7.450 grupos técnicos de proteção | Partições do curso, controle adicional no subconjunto HAM |
| Destino | Arquivos originais do Módulo 1 | Diretório novo por execução, manifesto próprio |
| Uso | Entradas do experimento visual | Fatores, auditoria e comparações descritivas por fonte |

O pipeline lê o original, verifica o inventário, valida a tabela central, reconcilia identificadores, consolida os campos, enriquece as unidades e exporta CSV e Parquet. Uma execução parcial fica em diretório temporário. A publicação exige destino novo. Cada Parquet foi reaberto e comparado ao DataFrame e o CSV de BI foi relido antes da publicação. Um segundo verificador compara as 43 colunas originais e reconta em SQLite, por chave composta, os números de imagens, o diagnóstico e o alvo consolidados.

As duas execuções em destinos diferentes produziram os mesmos hashes dos **19 produtos** conferidos pelo manifesto, no mesmo ambiente Windows/Python. A execução completa de testes passou em **56 casos**, incluindo os 50 anteriores do ramo de Engenharia e seis casos novos. O ML da outra branch não foi executado. [Casos dos testes](../reports/multibase/testes.json) · [Contrato de consumo](contrato_multibase.md) · [Guia de reprodução](guia_reproducao_multibase.md)

## Aceite e backlog

| Cartão | Entrega de engenharia | Situação do cartão |
|---|---|---|
| B09 | Inventário, esquemas, grãos, uso e relações | Concluído para engenharia |
| B10 | Imagens por fonte, classe e modalidade | Parcial · falta gráfico e apresentação coletiva |
| B11 | Contagem por unidade e por paciente identificável | Concluído para engenharia |
| B12 | Lista de problemas, impacto, ações e limites | Concluído para engenharia |
| B13 | Distribuições por fonte em dois grãos | Parcial · gráficos e interpretação da equipe |
| B14 | Comparação PAD com/sem respostas e cobertura dos sintomas | Parcial · falta conclusão do responsável |
| B15 | Unidades acadêmicas e EDA conservadora, com reconciliação | Concluído para engenharia |
| B16 | Sexo, idade, seis regiões do pacote e tabelas de equivalência | Parcial. Faltam proposta de maior detalhe e critério acordado para exposição solar. |
| B17 | Tabelas de todas as fontes e subconjunto com biópsia | Concluído para engenharia · interpretação coletiva pendente |

**Concluído** para os critérios de localização, inventário, integridade, análise documental, identificação das seis bases, recontagens, auditoria, registro de problemas, tratamento, padronização, produtos por imagem e por unidade, EDA, BI, compatibilidade com ML, avaliação dos nove cartões, testes locais, reprodução no mesmo ambiente, relatório técnico e contribuição individual. A entrega no GitHub é proposta para revisão em PR. **Parcial** para o aceite coletivo até revisão de grãos, convenção de malignidade e interpretações dos cartões. O conjunto conservador já pode alimentar a análise descritiva da equipe com os denominadores documentados. Ele não oferece independência verificável de pacientes entre as seis fontes.

## Conferência final sobre os arquivos entregues

O verificador releu os hashes dos 56 arquivos da pasta oficial e dos 19 produtos da entrega e da réplica. Os hashes dos produtos também coincidem com o inventário versionado. O catálogo e as evidências HAM foram consultados independentemente das colunas derivadas. Para as 7.470 lesões HAM o verificador reconstruiu, por conectividade entre IDs, quais lesões precisam permanecer juntas. A associação obtida coincide com os grupos do Parquet. As partições acadêmicas foram conferidas contra a origem; o subconjunto EDA foi conferido coluna a coluna e as contagens de todas as células do CSV de BI foram recalculadas no Parquet. [Resultado da auditoria](../reports/multibase/aceite_independente.json)

Os seis vínculos cruzados abaixo foram revisados individualmente na ordem do recibo local. Cada linha une duas lesões em um componente distinto. Os seis têm correspondência publicada e bytes e pixels distintos na auditoria HAM. A similaridade é a registrada na fonte. O CSV individual preserva IDs, método e outras evidências para a revisão em ambiente autorizado.

| Caso | Partições acadêmicas das pontas | Similaridade publicada | Imagens do componente |
|---|---|---:|---:|
| 1 | teste e treino | 0,966134 | 2 |
| 2 | teste e treino | 0,965564 | 2 |
| 3 | treino e validação | 0,964389 | 2 |
| 4 | teste e treino | 0,972550 | 3 |
| 5 | treino e validação | 0,954566 | 2 |
| 6 | validação e teste | 0,951739 | 2 |

O quarto componente explica por que 12 unidades em quarentena abrangem **13 imagens**. Verificamos no produto exportado a partição ML nula nas 12 unidades e a igualdade com a partição acadêmica nas demais. Restam 19.862 unidades com partição ML preenchida. O arquivo individual local é `reports/private/multibase_seis_vinculos.csv`; seu SHA-256 consta do resultado agregado.

**Cartões.** B09 foi confrontado com o inventário físico e os esquemas. B10 teve os totais por fonte e as tabelas de classe e modalidade conferidos. B11 e B15 tiveram recontagem SQL das chaves e reconciliação do subconjunto EDA. B12 incluiu a inspeção dos componentes acima. B13 teve os denominadores por fator, fonte e grão verificados. Em B14 foram recontados os campos preenchidos e ausentes em cada grupo de respondentes PAD. B16 teve as equivalências entregues conferidas pelo manifesto, além da validação de idade e sexo na construção. B17 teve cada denominador e cada contagem positiva recalculados, inclusive nas fontes sem biópsia informada. A tabela de aceite anterior identifica as entregas coletivas pendentes. Os gráficos de B10 e B13, as conclusões de B14 e a interpretação de B17 seguem com os responsáveis.

A execução final passou em 58 testes locais, inclusive os que exigem arquivos reais. O recibo da execução de 56 testes continua disponível como registro da etapa anterior. [Recibo final por caso](../reports/multibase/testes_aceite.json)
