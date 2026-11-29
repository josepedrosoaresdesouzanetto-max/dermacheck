# Dicionário dos produtos

A descrição original de cada campo está nas 180 linhas de `02_dados/00_dicionario_de_dados.csv` e no DOCX do professor. A lista de todas as colunas realmente exportadas e seus tipos é gerada a partir dos quatro Parquets. [Esquemas por arquivo](../reports/multibase/esquemas.csv)

| Campo ou família | Significado |
|---|---|
| base, modalidade | Fonte científica e tipo de aquisição. A modalidade pode variar entre vistas da mesma lesão. |
| id_imagem, id_grupo | Chaves publicadas da imagem e da partição. O segundo campo tem significado específico de cada fonte. |
| unidade_id, tipo_unidade | Identificação dentro da fonte e natureza da unidade. Valores possíveis são lesao_documentada, grupo_quase_duplicatas e identificador_imagem_como_grupo. |
| id_paciente | ID documentado apenas no PAD. Nulo nas demais fontes. |
| n_imagens | Quantas linhas da tabela por imagem contribuíram para essa unidade. |
| diagnostico, maligno | Classe acadêmica e alvo binário. Um conflito na consolidação gera nulo e registro auditável. |
| idade, idade_valida, faixa_etaria | Idade publicada, idade positiva e intervalo em anos. Faixas <30, 30–44, 45–59, 60–74 e 75+. |
| sexo, sexo_pad | Valor da fonte e codificação masculino/feminino quando disponível. |
| local_anatomico, regiao_corpo | Texto da fonte e região padronizada segundo a tabela do pacote. |
| fototipo, grupo_fototipo | Fototipo publicado e agrupamentos I–II, III–IV, V–VI quando há informação. |
| confirmado_biopsia, tipo_confirmacao | Indicador de confirmação e método documentado. Nulo expressa informação indisponível. |
| fuma, bebe_alcool, usa_agrotoxico, historico_cancer_pele, historico_cancer | Respostas binárias PAD. Falso é resposta conhecida. |
| lesao_*, diametro_* | Sintomas, características e diâmetros em milímetros segundo o material fornecido. |
| rede_pigmentar até conduta_medica | Critérios e avaliações do Derm7pt. Critérios especializados exigem contexto de aquisição. |
| particao, particao_oficial_derm7pt | Divisões acadêmica e oficial. Escolher uma convenção por experimento. |
| grupo_ml, particao_ml | Identificador de proteção dentro da fonte e divisão após quarentena dos componentes HAM que cruzam partições acadêmicas. |
| prod_*, v8_* | Predições históricas fornecidas para imagens de teste. Excluídas dos fatores preditores. |
