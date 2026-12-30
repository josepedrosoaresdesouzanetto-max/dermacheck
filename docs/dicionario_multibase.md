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

## Denominadores confirmados

**Imagem** é uma linha do catálogo identificada por (base, id_imagem), totalizando 42.395 registros. **Unidade acadêmica** é (base, unidade_id), com 24.323 valores. **Lesão documentada** é a unidade considerada adequada à análise conservadora após retirar 2.365 grupos de quase duplicatas e 2.084 grupos ISIC baseados no ID da imagem. O total desse recorte é 19.874. Esses identificadores têm validade dentro da fonte.

**Paciente** é a pessoa com identificador documentado. O PAD contém 1.373 IDs para 1.891 lesões. **Grupo técnico** é o componente usado para manter registros relacionados na mesma partição. A partição de uma foto, a identidade da lesão e a identidade do paciente podem ter grãos diferentes. O número zero na coluna pacientes_pad das demais fontes significa zero identificadores PAD disponíveis naquela fonte. [Perfil por fonte](../reports/multibase/perfil.csv)

Na versão multibase 1.1, `diagnostico_nome` é a denominação textual do código acadêmico. Nas tabelas por unidade, as 13 unidades cujo diagnóstico diverge entre imagens têm código e nome nulos. O grão é o par (base, unidade_id). Uma unidade pode ter várias modalidades, consultáveis na tabela por imagem. Uma região anatômica, por si, não mede exposição solar individual. [Homologação](auditoria_independente_final_modulo1.md)
