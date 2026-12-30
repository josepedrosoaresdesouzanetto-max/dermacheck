# Dicionário de leitura | Pedro Netto

Para as 47 colunas da base limpa, consulte também campos.csv. Tipo pandas refere-se à preparação em memória. O leitor pode inferir booleanos diferentes conforme a presença de nulos.

| Campos | Significado e regra |
|---|---|
| base, unidade_id | Fonte e chave de unidade dentro da fonte. Usar juntas. |
| id_grupo, modalidade, n_imagens | Grupo original, modalidades distintas unidas por barra vertical e quantidade de vistas. No PAD o grupo representa paciente. |
| particao | Divisão acadêmica original para rastreio. Para treinamento, consultar o contrato ML 1.1 e suas exclusões. |
| confirmado_biopsia | Verdadeiro indica confirmação registrada. Falso e nulo são distintos. |
| maligno | Alvo do curso, inclui lesões pré-malignas na regra fornecida. Não identifica um diagnóstico individual novo. |
| locais_fonte, estado_local | Termos originais distintos separados por barra vertical. Estado unico significa uma categoria conhecida, ausente indica nenhuma e divergente indica mais de uma. O local original por imagem está na versão 1.1. |
| regiao_corpo, regiao_15 | Agrupamento original de seis regiões e proposta com 15 categorias. Termos genéricos continuam amplos. Ver correspondencia.csv. |
| regiao_exposta_ao_sol, solar_alternativo | Indicador de exposição habitual potencial e cenário que inclui antebraço. sim representa potencial habitual, nao representa outros padrões, vazio representa indeterminação. |
| exposicao_solar_medida | Campo reservado inteiramente nulo por falta de medida individual. |
| idade_valida, faixa_etaria | Anos positivos e faixas abaixo de 30, 30–44, 45–59, 60–74, 75 ou mais. São campos consolidados separadamente. Se duas idades divergirem na mesma faixa, a faixa pode ser conhecida. |
| sexo_pad | masculino ou feminino conforme fonte. Nulo indica informação indisponível ou conflito. |
| fototipo, grupo_fototipo | Escala registrada 1–6 e pares I–II, III–IV e V–VI. |
| fuma, bebe_alcool, usa_agrotoxico, historico_cancer_pele, historico_cancer | Respostas registradas no PAD. Ausência não representa resposta negativa. |
| lesao_sangra, lesao_doi, lesao_coca, lesao_elevada, lesao_cresceu, lesao_mudou, elevacao | Indicadores de sintomas ou aparência e categoria de elevação dos metadados de lesão, com cobertura dependente da fonte. |
| diametro_1_mm, diametro_2_mm, diametro_maior_mm | Dois eixos e maior diâmetro em milímetros. |
| rede_pigmentar, estrias, pigmentacao, estruturas_regressao, pontos_globulos, veu_azul_esbranquicado, estruturas_vasculares, escore_7_pontos | Categorias e escore originais de Derm7pt. Mantidos para estratificação descritiva, sem interpretar diagnóstico. |
| tem_agua_encanada, tem_rede_esgoto, origem_pai, origem_mae | Informações declaradas de infraestrutura e origem parental. Não inferir características pessoais a partir delas. |

## Tabelas B17

O separador é vírgula e o decimal é ponto. recorte=todas utiliza todas as unidades daquele grão. biopsia exige verdadeiro. base=TOTAL inclui as fontes. fator e valor definem a categoria, com vazio reservado à ausência e 0.0/1.0 para indicadores falsos/verdadeiros. unidades inclui alvos desconhecidos. alvos_conhecidos é o denominador de percentual. positivas ou malignas é o numerador. Se o denominador é zero, não há proporção. Um estrato inexistente pode não gerar linha. Consulte os CSVs gerais para ver fontes com zero casos.

Cada fator é tabulado separadamente. Não some fatores, recortes, níveis de agregação ou grãos. complementares.csv detalha variáveis da base documentada, incluindo categorias raras. Restrito ao ambiente autorizado. Nenhuma coluna de controle deve ser interpretada como preditor automaticamente.
