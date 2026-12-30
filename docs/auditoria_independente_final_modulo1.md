# Homologação técnica do Módulo 1 do DermaCheck

## 1. Resumo executivo

**APROVADO COM RESSALVAS para integração da revisão multibase 1.1.** EDA e BI podem consumir os produtos no grão documentado. O consumidor de ML precisa selecionar explicitamente uma das três partições autorizadas. A integração recuperou a descrição de 21.436 diagnósticos que já tinham código acadêmico. O controle de quarentena passou no confronto com o catálogo e com os vínculos publicados da engenharia HAM. Há diferenças materiais no XLSX central e no exemplo de seleção do notebook do professor.

## 2. Escopo e controle de versão

Revisão automatizada de 29/11/2026, iniciada na árvore limpa de `feature/integracao-seis-bases` em `c1b29fe`, PR 2 aberto contra `main` em `ff65b5d`. A branch de ML estava em `ede04a5`. O Actions do ponto de partida passou. Os commits desta homologação pertencem à branch do PR. A decisão de merge cabe aos revisores. [PR e verificações por commit](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/2)

## 3. Ambiente e fontes

Windows, CPython 3.13.5, ambiente virtual novo, instalação com restrições de versão e sem cache do pip. O pacote acadêmico tem 56 arquivos, 50.235.777 bytes descompactados e SHA-256 do ZIP `71b75be6d88ea8aac8044fa924940f7bd5a544e73ef1d18ae784f9595a74b3e4`. Foram lidos os cinco DOCX, os dois notebooks como texto, as planilhas, o dicionário, o backlog e os checklists. As duas entradas adicionais da HAM tiveram seus bytes confrontados com o recibo histórico versionado. O processamento de pixels da HAM pertence à entrega anterior. [Inventário 1.1](../reports/multibase/inventario_1_1.json) · [Ambiente e hashes](../reports/multibase/homologacao_reproducao.json)

## 4. Código inspecionado

O diferencial Python da integração desde a base contém `multibase.py` (entrada, reconciliação e exportação), `multibase_review.py` (SQL e réplica), `multibase_acceptance.py` (grafo, quarentena e recibo), `multibase_strata.py` (estratos), `test_multibase.py` e `test_multibase_acceptance.py`. Foram confrontados os caminhos de leitura, chaves, cardinalidade de junções, propagação dos nulos, partições, dependências, limpeza de temporários e publicação. O construtor usa memória proporcional ao pacote e registra a raiz local no manifesto privado. O verificador de reprodução precisa de acesso autorizado a essa raiz. A inspeção de código e as falhas simuladas cobrem o fluxo multibase. O teste de portabilidade é de contrato em Linux, a reprodução integral foi em Windows.

## 5. Testes executados

No ponto de partida, **58/58** testes passaram. Na primeira execução dos 14 novos cenários adversariais, 11 falharam e três passaram. Depois das correções, a suíte final passou em **78/78**, com zero falhas, erros ou pulos. São 62 casos portáveis e 16 casos com arquivos reais. Ruff e a verificação das dependências instaladas também passaram. A suíte exercita CSV truncado e ausente, coluna faltante ou extra, chave nula, vazia ou repetida, entrada que multiplicaria uma junção, categoria nova, classe inválida, consenso conflitante, partição ausente ou inválida, arquivo adulterado, inventário incompleto, diretório ocupado e interrupção de escrita. Os testes reais recalculam cada célula do BI e dos novos anexos dos cartões. [Casos e resultados](../reports/multibase/homologacao_reproducao.json)

## 6. Auditoria independente dos dados

SQLite reconstruiu a quantidade de imagens por unidade e o consenso de 16 campos a partir do CSV central. A conferência ligou fotos PAD aos IDs do CSV bruto e verificou o conteúdo das colunas suplementares após a junção. As 43 colunas de entrada se reconciliam com o Parquet por imagem. Os oito CSVs em formato alternativo foram relidos e comparados. Nas quatro planilhas formatadas, as multiplicidades de IDs nas quatro abas de dados coincidem com os produtos correspondentes. Na aba de unidades, todas as 24.323 contagens de fotos conferem e todas as classes com consenso concordam. A comparação integral do XLSX central homônimo por chave encontrou as exceções da seção 16. A conferência não certifica fórmulas ou gráficos de todas as abas.

## 7. Seis bases verificadas

| Fonte | Imagens | Unidades acadêmicas | Lesões documentadas na EDA | Controle de origem |
|---|---:|---:|---:|---|
| HAM10000 | 10.015 | 7.470 | 7.470 | ID de lesão e classe contra a origem HAM |
| ISIC 2019 | 15.316 | 6.461 | 4.377 | 2.084 unidades com ID da própria imagem excluídas da EDA |
| MILK10k | 10.306 | 5.153 | 5.153 | Vínculo imagem–lesão no CSV bruto |
| PAD-UFES-20 | 2.298 | 1.891 | 1.891 | Lesão por paciente e número da lesão, 1.373 pacientes |
| Derm7pt | 1.966 | 983 | 983 | Folds oficiais confrontados com os índices, 616 divisões diferentes da acadêmica |
| Fitzpatrick17k | 2.494 | 2.365 | 0 | Grupos de quase duplicatas, sem ID biológico certificado |

## 8. Granularidade

Uma imagem é uma linha do catálogo na chave (base, id_imagem). Uma unidade acadêmica é uma linha em (base, unidade_id). O total de 24.323 inclui os dois tipos de proxy. A EDA conserva 19.874 lesões documentadas nas fontes. Um paciente é contável quando há chave de pessoa. No PAD um paciente pode contribuir com várias lesões. O grupo de proteção de ML pode reunir lesões distintas por vínculo técnico ou por paciente. Nenhum desses totais mede o número de pessoas distintas entre instituições. [Definições](dicionario_multibase.md)

## 9. Transformações

As 90 idades zero permanecem no dado bruto e ficam ausentes em idade válida. As faixas foram recalculadas a partir da idade positiva. Sexo foi confrontado com os valores de origem. O de-para tem 45 combinações observadas de localização, incluindo ausência, e usa as seis regiões do pacote. FOREARM está em membro superior. A malignidade reproduz as oito classes do curso, inclusive a convenção para akiec. A regra por unidade conserva o único valor conhecido e deixa ausente um valor conflitante. A restauração do nome longo usa o dicionário unívoco observado nos registros de imagem. Todos os códigos e alvos permaneceram iguais, célula a célula.

## 10. Duplicações e conflitos

O catálogo não apresentou linhas integralmente repetidas ou IDs de imagem reutilizados entre fontes. Foram recontados 79 conflitos campo × unidade. No Fitzpatrick17k ocorreram 13 conflitos de classe, nove de alvo e 33 de fototipo. No ISIC foram 15 de idade, seis de faixa etária, dois de região e um de sexo. Há 28 casos Derm7pt presentes apenas na tabela ampliada de características, preservados em arquivo de reconciliação. A planilha de unidades atribui um alvo a cada linha e registra 10.915 positivos. A regra auditada tem 10.911 positivos entre 24.314 alvos conhecidos e mantém os nove conflitos visíveis.

## 11. Vínculos e quarentena

A auditoria reconstruiu o grafo HAM com os 35 vínculos protegidos e conferiu a partição das duas pontas no catálogo. Seis arestas cruzam partições e formam seis componentes afetados. São 12 unidades e 13 imagens. A coluna particao reproduz o catálogo. Todas as 12 unidades têm particao_ml nula. Entre as 19.862 liberadas, cada par (base, grupo_ml) ocupa uma só partição. Há 13.922 unidades em treino, 3.002 em validação e 2.938 em teste. No PAD, grupo_ml corresponde ao paciente.

| Caso local na ordem do recibo | Partições das pontas | Imagens no componente |
|---|---|---:|
| 1 | teste / treino | 2 |
| 2 | teste / treino | 2 |
| 3 | treino / validação | 2 |
| 4 | teste / treino | 3 |
| 5 | treino / validação | 2 |
| 6 | validação / teste | 2 |

A busca no código Python desta branch e da branch de ML não encontrou treinador que consuma o novo Parquet. O notebook acadêmico 02, célula 10, usa particao e reúne treino e validação. Reconstruindo somente sua seleção de casos completos, dez unidades em quarentena voltariam a entrar e três componentes conhecidos apareceriam nos dois lados da avaliação. A seleção recomendada usa uma lista positiva em particao_ml. O guia traz o exemplo executável. Para incorporar as unidades em outro experimento, a equipe deverá atribuir componentes inteiros antes da divisão e versionar o novo manifesto. [Recibo do grafo](../reports/multibase/homologacao_aceite.json) · [Consumo seguro](guia_reproducao_multibase.md)

## 12. Auditoria individual dos produtos

| Produto | Linhas × colunas ou conteúdo | Verificação |
|---|---|---|
| multibase_imagens.parquet | 42.395 × 46 | CSV original, chave, paciente e tipo de unidade |
| multibase_lesoes.parquet | 24.323 × 43 | Consenso SQL, multiplicidades, nomes e detalhes |
| multibase_eda.parquet | 19.874 × 43 | Igualdade integral com o recorte por tipo reconstruído |
| multibase_ml_metadata.parquet | 19.874 × 16 | Chaves e campos comuns à EDA, fatores, grupos e elegibilidade |
| multibase_bi.csv | 143 × 6 | Frequência em cada combinação, inclusive nulos |
| ausencias.csv | 1.978 × 6 | Nulos e marcadores textuais por base, classe e campo |
| caracteristicas_fora_catalogo.csv | 28 × 37 | Diferença de chaves e conteúdo dos detalhes |
| classes.csv | 57 × 5 | Frequências por fonte, modalidade, classe e alvo |
| comparacao_origens.csv | 104 × 5 | Frequências gerais e por base, com e sem restrição a biópsia |
| conflitos.csv | 79 × 4 | Número de valores conhecidos distintos por campo |
| fatores.csv | 251 × 4 | Valores e frequências de cada fator da EDA |
| idade.csv | 88 × 4 | De-para da idade e faixa com frequências |
| localizacao.csv | 45 × 3 | Frequências do texto original e região |
| sexo.csv | 6 × 3 | Frequências do texto original e sexo padronizado |
| particoes_ham.csv | 35 × 5 | Arestas e partições contra a origem |
| perfil.csv | 6 × 5 | Recontagem por fonte, paciente e unidade |
| questionario_pad.csv | 29 × 5 | Recontagem de respostas, alvos, idade e sexo |
| particao_auditada.json | 3 contadores | Recontagem no grafo e no Parquet |
| reconciliacao.json | 8 espelhos CSV e 4 abas | Reexecução das leituras e conferências |

O manifesto local acompanha os 19 produtos. Os tipos Arrow dos quatro Parquets foram comparados com o esquema versionado. Linhas, colunas, contagem de nulos e SHA-256 dos arquivos tabulares estão no recibo. [Comparação por produto](../reports/multibase/homologacao_reproducao.json)

## 13. Reprodutibilidade

A reprodução da revisão 1.0 conferiu os 19 hashes publicados no ponto de partida. A revisão 1.1 foi construída duas vezes em diretórios novos. Os 19 hashes e o manifesto local coincidiram entre as duas execuções. Os três CSVs de estratos também reproduziram os bytes versionados. Entre 1.0 e 1.1, 17 dos 19 produtos conservaram o SHA-256. A comparação dos outros dois verificou todas as colunas. Apenas as células de nome anteriormente vazias mudaram, 21.436 nas unidades e 17.000 no seu subconjunto EDA. A reprodução abrange o pipeline multibase com as duas entradas HAM verificadas. Mover a raiz física altera o campo de proveniência do manifesto. [Guia de reprodução](guia_reproducao_multibase.md)

## 14. Segurança e governança

O pacote, as imagens, as tabelas individuais, o manifesto com raiz local e os IDs dos pares ficam no ambiente autorizado. O arquivo individual desta execução é `reports/private/homologacao_vinculos_1_1.csv`. O checksum consta do recibo agregado. A distribuição pública do código de auditoria não concede direitos de redistribuição dos dados. As versões 1.0 e 1.1 ocupam diretórios diferentes. Os notebooks fornecidos foram inspecionados como documentos.

## 15. Matriz B09 a B17

A atribuição de próximas ações abaixo registra a data da homologação. Para a divisão atual, consultar os repasses de [Bruno](repasse/bruno.md), [Vinicius](repasse/vinicius.md) e [Pedro](repasse/pedro.md).

Critérios extraídos do backlog e dos checklists da Sprint 1 e da Sprint 2. A coluna final identifica a próxima ação. Os anexos da homologação são agregados adicionais, fora dos 19 produtos do contrato.

| Cartão | Critério oficial resumido | Evidência e verificação | Engenharia e próxima ação |
|---|---|---|---|
| B09 | Mapa arquivo, grão, linhas, uso e relação com planilhas | Inventário de 56 originais, quadro de oito CSVs do relatório e reconciliação das quatro abas | Entregue. Pedro apresenta o mapa no quadro do grupo. |
| B10 | Perfil de origem, modalidade, % de malignas, gráfico e explicação sobre o uso no celular | classes.csv e B11 permitem recalcular proporções em imagens. PAD contém fotos clínicas de celular. | Dados validados. BI/EDA e equipe preparam gráfico e explicação. |
| B11 | Amostra, positivas, fotos por unidade e efeito de trocar o grão | Perfil SQL em b11_graos.csv, confrontado com Parquets e planilha. ISIC tem a maior média, 2,37. | Entregue com denominadores. Pedro explica proxies e o peso das vistas. |
| B12 | Nulos de 00 e 06, problemas conhecidos e impacto | b12_ausencias.csv inclui todas as colunas das duas entradas. Casos conflitantes, XLSX e partições testados. | Entregue. Equipe registra as ressalvas na apresentação. |
| B13 | Distribuições, comparação por alvo, gráficos e 2–3 frases | fatores_seis_fontes.csv e b17_fatores_eda.csv. Denominadores por grão e células por alvo recontados. | Insumos entregues. EDA faz gráficos e interpretação por fonte. |
| B14 | Comparar com/sem questionário, benignas e positivas, concluir sobre seleção | 1.179 lesões com cinco respostas, 1.081 positivas e 98 benignas. Das 712 restantes, 396 positivas. Cobertura testada por campo. | Tabelas validadas. EDA e equipe redigem a conclusão sobre o viés. |
| B15 | Base por lesão, campos selecionados, partição e decisões | EDA de 19.874 lesões. Origem e partição preservadas. Modalidade e id_grupo ficam na tabela de imagens, consultáveis por base e unidade, pois uma lesão pode ter duas modalidades. | Engenharia entregue. Consumidor agrega modalidades antes de juntar para evitar multiplicar linhas. |
| B16 | De-para, sexo, idade zero e faixas, proposta de cerca de 15 regiões e exposição solar | Três de-para conferidos. A fonte disponibiliza seis regiões. Exposição solar individual carece de medida ou protocolo. | **Parcial.** Equipe e orientação científica devem acordar critérios e distinguir indicador anatômico de exposição medida. |
| B17 | Comparação geral, por fonte e só biópsias em cada fator, com interpretação | b17_fatores_eda.csv tem numerador, denominador e percentual para nove fatores demográficos e de hábitos. O anexo amplo registra também as fontes sem biópsia. | Insumo descritivo validado. EDA define fatores adicionais específicos de fonte e redige o parágrafo interpretativo. |

[Anexo B11](../reports/multibase/homologacao_cartoes/b11_graos.csv) · [Anexo B12](../reports/multibase/homologacao_cartoes/b12_ausencias.csv) · [Anexo B17](../reports/multibase/homologacao_cartoes/b17_fatores_eda.csv)

## 16. Achados, gravidade e evidência

Linhas do código corrigido no commit `4f614ab`. As referências aos materiais acadêmicos usam aba ou célula para permitir localização na fonte.

| Gravidade | Local e evidência | Causa, impacto e encaminhamento |
|---|---|---|
| Alta | 02_dados/00_base_unica.xlsx, aba central, 1.822.985 células confrontadas por chave | 5.629 escores prod e 6.787 v8 divergem do CSV. Em cada coluna de diâmetro, uma data ocupa a célula que no CSV vale 1,2 mm. Os valores são compatíveis com conversão de formato na planilha. A integração usa o CSV conciliado com o espelho e as predições. Fonte original preservada, teste real de regressão. |
| Alta | 04_notebooks/02_fatores_associados.ipynb, célula 10 | Seleção por partição acadêmica volta a misturar componentes. O exemplo atualizado e o teste de elegibilidade usam particao_ml. O notebook original permanece como evidência. |
| Média | src/dermacheck/multibase.py, build, linha 287 e complete_names, linha 239 | O enriquecimento trazia o nome longo só de 06, cuja cobertura é PAD e Derm7pt. Faltava descrição em 21.436 unidades com código inequívoco. Correção determinística e teste de ambiguidades. |
| Média | src/dermacheck/multibase.py, unique, linha 87 e image_table, linha 132 | Chaves com espaços, partição inválida ou nula em grupo misto e deriva simultânea do esquema podiam ultrapassar a primeira validação. O ZIP fixo mitigava o impacto nesta entrega. A importação passou a rejeitar esses casos explicitamente. |
| Média | src/dermacheck/multibase_strata.py, tables, linha 12 | Falha injetada na segunda escrita deixava o primeiro CSV no destino final. Publicação por diretório temporário e renomeação, com regressão para interrupção e destino ocupado. |
| Baixa | src/dermacheck/multibase_review.py, review, linha 36 | O verificador isolado iterava sobre os nomes autodeclarados e dois manifestos incompletos podiam concordar. Contrato explícito de 19 nomes e conferência da árvore física antes de ler os produtos. |
| Média | docs/relatorio_engenharia_multibase.md, tabela de aceite 1.0 e backlog B12/B16/B17 | O aceite anterior omitia requisitos específicos. Foram acrescentadas as ausências da tabela 06 e as comparações por fator. B16 passou a parcial e as próximas ações estão individualizadas. |
| Informativa | 05_planilhas_formatadas/01_fatores_cancer_por_lesao.xlsx, aba de unidades | O primeiro registro de um grupo pode divergir do consenso. Explicita-se a diferença de quatro positivos no total e nove alvos sem consenso. A decisão preserva os dados de origem. |

## 17. Correções aplicadas

O commit `4f614ab` contém as correções de exportação e validação e os testes adversariais. A homologação acrescenta testes independentes em dados reais, anexos SQL e documentação de consumo. O diretório novo dos dados é `data/multibase/entrega-1.1/`. A versão anterior segue em `data/multibase/entrega/`. A saída de BI e o Parquet de ML conservaram seus hashes.

## 18. Pendências

A equipe precisa revisar o PR, o significado acadêmico do alvo e os critérios de B16. A interpretação, os gráficos e a apresentação estão atribuídos na matriz. O responsável pelos materiais acadêmicos pode avaliar o XLSX central e o exemplo de treino identificados. A aprovação humana deve ser registrada separadamente.

## 19. Limitações científicas

O pacote acadêmico multibase distribui metadados. A deduplicação visual entre as seis coleções e a independência entre pacientes de fontes distintas continuam desconhecidas. A cobertura de idade, fototipo, confirmação e questionário varia por fonte. Só HAM, MILK e PAD contribuem para o recorte de biópsia. A análise sustenta associações observacionais, condicionadas ao grão e à seleção da amostra. O material não estima risco individual ou prevalência populacional.

## 20. Conclusão técnica

O Módulo 1 está apto à integração para EDA, BI e preparação dos futuros experimentos, respeitando a seleção de lesões documentadas, o CSV de referência e a quarentena de ML. O parecer é automatizado e condicionado ao contrato 1.1. A validação científica e o aceite humano da equipe permanecem pendentes.

## 21. Evidências para revisão

[Recibo independente de aceitação](../reports/multibase/homologacao_aceite.json) · [Hashes antes/depois, dependências e testes](../reports/multibase/homologacao_reproducao.json) · [Inventário e hashes de origem](../reports/multibase/inventario_1_1.json) · [Contrato](contrato_multibase.md) · [Dicionário](dicionario_multibase.md) · [Reprodução](guia_reproducao_multibase.md) · [Contribuição e responsabilidade humana](relatorio_contribuicao_individual.md)
