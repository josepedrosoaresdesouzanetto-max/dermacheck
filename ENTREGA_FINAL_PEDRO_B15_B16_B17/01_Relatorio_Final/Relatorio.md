# DermaCheck

## Engenharia de Dados

**Pedro Netto** • Projeto Integrador FAP 2026

B15 · Base analítica por lesão\
B16 · Padronização e localização anatômica\
B17 · Comparações por origem e confirmação

**21 de dezembro de 2026**\
Entrega técnica para revisão • Prazo de 25/12/2026

### Parecer executivo

A versão 1.1 foi preservada. A nova derivação reúne 19.874 lesões documentadas e mantém uma trilha separada para as 24.323 unidades acadêmicas. A equipe pode revisar os resultados e reproduzir os arquivos em ambiente autorizado.

A classificação em 15 regiões e o indicador de potencial habitual de exposição solar aguardam validação metodológica. O acesso à base individual ainda precisa ser confirmado pela equipe.

[Revisão no GitHub · PR 5](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/5)

---

## B15 • Da imagem à unidade de análise

### Escopo e arquitetura

O guia de 04/12, o backlog e a revisão de 21/12 definem a preparação por lesão, a padronização e o controle da origem. A base única e o catálogo fornecem as referências de imagens. A engenharia confere as chaves nos originais, consolida os campos e une as características por fonte e unidade. A derivação agrega as modalidades antes da junção e gera o Parquet limpo, os mapas de correspondência e os agregados por fator.

| Fonte | Fotos | Unidades acadêmicas | Lesões documentadas |
|---|---:|---:|---:|
| Derm7pt | 1.966 | 983 | 983 |
| Fitzpatrick17k | 2.494 | 2.365 | 0 |
| HAM10000 | 10.015 | 7.470 | 7.470 |
| ISIC 2019 | 15.316 | 6.461 | 4.377 |
| MILK10k | 10.306 | 5.153 | 5.153 |
| PAD-UFES-20 | 2.298 | 1.891 | 1.891 |
| **Total** | **42.395** | **24.323** | **19.874** |

A unidade analítica é o par base e unidade_id. O PAD tem 1.373 pacientes. Nele, o sufixo de vista é retirado do identificador de imagem e a chave é verificada com paciente e lesão. Há 6.136 unidades com duas modalidades. Contar cada fotografia daria mais peso a casos com mais vistas.

### Por que o denominador muda

Os 2.365 grupos técnicos de similaridade da Fitzpatrick17k e os 2.084 IDs substitutos da ISIC permanecem no quadro amplo. Não há evidência suficiente para chamá-los de lesões distintas. As 28 entradas Derm7pt presentes apenas nos detalhes ficam fora do catálogo. Não se garante independência de pacientes entre fontes.

Fonte dos totais • Perfil e contrato multibase 1.1, recibo P1 e geral_documentadas.csv. Os números representam o pacote acadêmico, não a totalidade dos acervos originais.

---

## B15 • Qualidade e rastreabilidade

### Primeira foto e consenso

O notebook acadêmico 02 conserva a primeira foto. A preparação 1.1 considera todos os valores conhecidos da mesma unidade. Quando há um só valor conhecido, ele prevalece. Em divergências, a coluna fica nula e o conflito é registrado. As duas regras recuperam as mesmas 24.323 chaves.

| Método | Positivos | Alvos conhecidos | Percentual |
|---|---:|---:|---:|
| Primeira ocorrência | 10.915 | 24.323 | 44,88% |
| Consenso 1.1 | 10.911 | 24.314 | 44,88% |
| Lesões documentadas | 8.751 | 19.874 | 44,03% |

O arredondamento pode esconder a diferença de numeradores. Nove conflitos de alvo na Fitzpatrick17k explicam a mudança. No recorte documentado, nenhuma classificação de alvo diverge da primeira fotografia.

### Conflitos e lacunas

Foram recontados 79 conflitos de campo por unidade. São 13 de diagnóstico, nove de alvo, 33 de fototipo, 15 de idade, seis de faixa etária, dois de região original e um de sexo. Uma unidade pode aparecer em mais de um campo. A recuperação de um fototipo antes ausente explica a 34ª diferença desse campo frente à primeira ocorrência.

| Campo na base limpa | Ausências | Leitura |
|---|---:|---|
| Idade válida | 1.121 | Idades distintas podem cair na mesma faixa |
| Faixa etária | 1.112 | Consenso calculado por campo |
| Sexo | 790 | Nulo equivale a não informado |
| Biópsia | 5.360 | Sem registro não equivale a falso |
| Fototipo | 18.695 | Cobertura limitada no recorte documentado |

A verificação de unicidade usa fonte e identificador. Ela não identifica todas as possíveis repetições visuais ou de pessoas. A derivação não altera imagens, classificações clínicas ou divisões do material fornecido.

Evidência • 02_B15_Base_Analitica/regra_notebook.csv e 05_Dicionario_de_Dados/campos.csv.

---

## B16 • De seis para 15 categorias

A versão anterior agrupava os locais em seis regiões. O campo regiao_corpo foi mantido. A nova variável regiao_15 usa equivalência exata após normalizar caixa e espaços. Os 44 termos mais a entrada vazia estão no mapa da pasta 03. Os termos amplos continuam amplos, sem presumir sublocalização.

| Categoria proposta | Lesões | Categoria proposta | Lesões |
|---|---:|---|---:|
| Face e orelha | 1.197 | Membro superior amplo | 2.319 |
| Couro cabeludo | 96 | Antebraço | 338 |
| Pescoço | 190 | Mão | 171 |
| Cabeça e pescoço amplo | 2.634 | Membro inferior amplo | 3.612 |
| Tronco anterior | 3.157 | Pé | 241 |
| Dorso | 2.186 | Acral | 144 |
| Tronco, outros | 3.183 | Genital ou oral | 69 |
| Glúteos | 21 | Sem categoria definida | 316 |

### Controle de ambiguidade

Das 19.874 lesões, 19.558 receberam uma região única, 312 não tinham local utilizável e quatro ficaram com categorias divergentes. Em duas havia termo genérico e específico de tronco. Nas demais, a discordância já existia entre as seis regiões. A regra conservadora deixa o novo campo vazio nos quatro casos. As grafias continuam em locais_fonte.

As 392 fotos FOREARM ficam em antebraço. As 129 fotos EAR ou ear ficam em face e orelha. O teste usa a palavra completa. O mapa conta imagens, enquanto a tabela acima conta lesões.

### Sexo e idade

Foram verificadas as 42.395 referências de imagem. Há 21.179 registros masculinos, 17.524 femininos e 3.692 sem informação. As 90 idades zero são preservadas na origem e anuladas na idade válida. Outras 4.901 fotos não tinham idade. As cinco faixas são abaixo de 30, 30–44, 45–59, 60–74 e 75 anos ou mais. Não houve imputação.

Evidência • correspondencia.csv, idade.csv, sexo.csv e criterio.json. A aceitação da taxonomia é decisão acadêmica.

---

## B16 • O que o indicador solar representa

### Definição operacional P1

O estudo MelBase diferencia regiões com exposição crônica, intermitente e protegida. Adaptamos essa distinção para a pergunta binária do cartão. A literatura orienta a hipótese anatômica. Não valida esta codificação para todas as classes e populações. A OMS destaca a influência de proteção e vestuário. Não há histórico individual de dose UV no pacote.

| Código | Critério proposto |
|---|---|
| sim | Potencial de exposição habitual em cabeça e pescoço, inclusive orelha, nariz e couro cabeludo. |
| nao | Outras regiões classificáveis, incluindo tronco, braços, pernas e palmas ou plantas explícitas. Pode haver exposição intermitente. |
| Vazio | Local ausente, divergente ou insuficiente. Mão, pé e acral genéricos não distinguem superfícies. Lábio e regiões genitais ou orais permanecem indeterminados. |

O campo exposicao_solar_medida permanece nulo em todas as linhas. O indicador não mede comportamento, dose, profissão ou proteção. A cobertura do couro cabeludo também é desconhecida. O arquivo criterio.json permite rever os termos sem modificar a origem.

### Sensibilidade à definição de antebraço

| Regra e grupo | Positivos | Conhecidos | Percentual |
|---|---:|---:|---:|
| P1 · sim | 2.820 | 4.097 | 68,83% |
| P1 · nao | 5.713 | 14.895 | 38,36% |
| Alternativa · sim | 3.129 | 4.435 | 70,55% |
| Alternativa · nao | 5.404 | 14.557 | 37,12% |
| Indeterminado nas duas | 218 | 882 | 24,72% |

A alternativa desloca 338 lesões do antebraço, com 309 alvos positivos, para o grupo sim. A diferença entre as proporções muda de 30,48 para 33,43 pontos percentuais. A escolha não deve depender do tamanho dessa diferença. O professor deve avaliar a definição antes de adotá-la como padrão.

Fonte • documentadas.csv, recorte todas, base TOTAL. Referências científicas na última página.

---

## B17 • Fonte e confirmação

### Percentual de alvos positivos por fonte

| Lesões documentadas | Todos os métodos | Com biópsia confirmada |
|---|---:|---:|
| Derm7pt | 291/983 · 29,60% | Sem casos informados |
| HAM10000 | 1.169/7.470 · 15,65% | 1.169/3.085 · 37,89% |
| ISIC 2019 | 2.066/4.377 · 47,20% | Sem casos informados |
| MILK10k | 3.748/5.153 · 72,73% | 3.719/4.942 · 75,25% |
| PAD-UFES-20 | 1.477/1.891 · 78,11% | 985/1.047 · 94,08% |
| **Total** | **8.751/19.874 · 44,03%** | **5.873/9.074 · 64,72%** |

![Comparação de percentuais por fonte 1](grafico1.svg)

### Interpretação para o cartão

A frequência do alvo varia de 15,65% na HAM10000 a 78,11% na PAD-UFES-20. Restringir a comparação às biópsias deixa apenas três fontes e muda quais casos de cada uma são observados. O total aumenta de 44,03% para 64,72%. A seleção de casos e a composição das fontes podem explicar diferenças. Por isso, cada comparação precisa indicar base, método de confirmação e denominador. A associação observada não estima efeito causal da biópsia, risco pessoal ou prevalência populacional.

O filtro exige confirmado_biopsia verdadeiro. Exclui 5.440 falsos e 5.360 desconhecidos. O alvo maligno segue a definição acadêmica que inclui pré-malignidade. Fitzpatrick17k aparece apenas no quadro amplo, com 1.823 positivos em 2.356 alvos conhecidos.

Fonte • geral_documentadas.csv e geral_academicas.csv. Ausência de casos elegíveis não é taxa zero.

---

## B17 • Como interpretar os fatores

### Comparação da proposta solar dentro de cada fonte

| Fonte | Potencial habitual | Outros padrões |
|---|---:|---:|
| Derm7pt | 40/81 · 49,38% | 248/840 · 29,52% |
| HAM10000 | 287/702 · 40,88% | 844/6.223 · 13,56% |
| ISIC 2019 | 711/1.095 · 64,93% | 1.314/3.184 · 41,27% |
| MILK10k | 1.174/1.458 · 80,52% | 2.562/3.658 · 70,04% |
| PAD-UFES-20 | 608/761 · 79,89% | 745/990 · 75,25% |

![Comparação de percentuais por fonte 2](grafico2.svg)

A diferença entre os grupos varia por base. No recorte com biópsia, são 1.915/2.437 (78,58%) contra 3.844/6.362 (60,42%). Permanecem 275 casos indeterminados, dos quais 114 positivos. Comparar as duas categorias sem mostrar as ausências pode mascarar diferenças de cobertura.

### Cobertura das comparações

Foram preservados os nove fatores originais, com três novos estratos de análise por fator anatômico ou solar. As tabelas documentadas e acadêmicas contêm 422 e 440 linhas. O suplemento restrito contém 1.367 linhas para 24 campos, incluindo idade, fototipo agrupado, sintomas, medidas, critérios especializados, condições de vida e origens parentais. Esses resumos de controle não substituem as interpretações clínicas ou modelos de outros cartões.

Para cada categoria, o percentual é 100 vezes os positivos divididos pelos alvos conhecidos. Os valores ausentes formam estrato próprio. TOTAL já inclui as fontes. Não se somam recortes aninhados.

Fonte • documentadas.csv, academicas.csv e complementares.csv. As comparações não foram ajustadas por idade, sexo ou outros confundidores.

---

## Validação e matriz de atendimento

| Antes | Agora | Resultado |
|---|---|---|
| Campos por imagem em tabelas separadas | 47 colunas, vistas agregadas e grupo preservado | B15 validado |
| Seis regiões e nenhuma aproximação solar | 15 categorias, P1 e alternativa | B16 implementado, sujeito a aceite |
| 257 linhas de fatores documentados | 257 reproduzidas dentro de 422 | B17 validado para P1 |
| 78 testes | 95 testes, 17 com dados reais | Zero falhas |

### Evidências de reprodução

O pacote original teve 56 arquivos conferidos. A reconstrução da versão 1.1 reproduziu os 19 produtos. O recibo dos 11 derivados coincidiu em duas execuções, inclusive a base limpa. A verificação independente conferiu os filtros, 2.229 linhas de fatores e 28 totais. O notebook foi executado localmente. A integração contínua executa apenas os testes portáteis.

| Requisito | Parecer e evidência |
|---|---|
| B15 • Chaves, perdas, consolidação e base limpa | Concluído e validado. Pastas 02 e 06. |
| B16 • Sexo, idade, faixas e de-para | Concluído e validado tecnicamente. Pasta 03. |
| B16 • Taxonomia e exposição potencial | Implementado, aguardando aprovação metodológica. Pasta 07. |
| B17 • Comparações e interpretação | Concluído e validado para os critérios declarados. Pasta 04 e este relatório. |
| Repasse, Trello e Colab | Pendente de canal restrito, confirmação de acesso e eventual aceite do notebook local como equivalente. |

### Parecer técnico

A engenharia pode ser usada para revisão e análise descritiva no recorte declarado. Uma mudança na regra solar exige recalcular os estratos afetados. A homologação acadêmica e o recebimento da base continuam externos à validação computacional.

---

## Referências e guia de consulta

### Fontes metodológicas

1. [Estudo multicêntrico MelBase, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10627180/). O agrupamento por sítio orienta a distinção entre exposição habitual, intermitente e áreas protegidas. A aplicação binária P1 e as exceções são propostas deste trabalho.
2. [Organização Mundial da Saúde • Radiation: Protecting against skin cancer](https://www.who.int/news-room/questions-and-answers/item/radiation-protecting-against-skin-cancer). Contexto sobre medidas de proteção e limites da aproximação por região.
3. Pacote DermaCheck FAP, fotografia de 09/10/2026. Backlog, cartões B15–B17, páginas 33, 46 e 59 da exportação. Dicionário de dados, CRISP-DM §3.2, pergunta de pesquisa §2.1, notebook 02 e catálogo de imagens.

### Acervos

- [Tschandl, Rosendahl e Kittler • HAM10000](https://doi.org/10.1038/sdata.2018.161). Catálogo e identificação de lesões dermatoscópicas.
- [ISIC Archive • Challenge 2019](https://challenge.isic-archive.com/data/). Dados, identificadores e créditos das coleções.
- [MILK10k • ISIC](https://challenge.isic-archive.com/landing/milk10k/). Referência de imagens clínicas e dermatoscópicas.
- [Pacheco et al. • PAD-UFES-20](https://pmc.ncbi.nlm.nih.gov/articles/PMC7479321/). Fotografias clínicas e metadados por lesão e paciente.
- [Kawahara et al. • Derm7pt](https://github.com/jeremykawahara/derm7pt). Critérios dermatoscópicos e diagnóstico.
- [Groh et al. • Fitzpatrick17k](https://github.com/mattgroh/fitzpatrick17k). Repositório do conjunto e documentação das anotações.

### Dicionário essencial e proveniência

base identifica a fonte. unidade_id distingue a unidade dentro da fonte. id_grupo conserva o agrupamento original. maligno é o alvo acadêmico. regiao_15 guarda a classificação proposta. regiao_exposta_ao_sol representa potencial habitual. Veja a pasta 05 para as demais definições.

Responsável pela entrega • Pedro Netto. Implementação e conferências com assistência automatizada documentada. Código e recibos no [PR 5](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/5), sobre a integração 6fce499 e o repasse 3489221. Dados individuais excluídos do pacote compartilhável.
