# Entregas dos cartões B12–B14

## B12 — Qualidade dos dados e problemas conhecidos

Usamos duas bases: a `00_base_unica.csv`, com 42.395 imagens, e a `06_base_caracteristicas_lesao.csv`, com 2.902 lesões.

### Valores ausentes

% de imagens sem o dado na base 00:

| Coluna | HAM10000 | ISIC 2019 | PAD-UFES-20 | MILK10k | Derm7pt | Fitzpatrick17k |
|---|---:|---:|---:|---:|---:|---:|
| idade_valida | 1% | 2,6% | 0% | 0,4% | 100% | 100% |
| sexo_pad | 0,6% | 2,2% | 35% | 0% | 0% | 100% |
| regiao_corpo | 2,3% | 6,2% | 0% | 0,6% | 0% | 100% |
| fototipo | 100% | 100% | 35% | 100% | 100% | 4% |
| confirmado_biopsia | 0% | 100% | 0% | 0% | 100% | 100% |
| hábitos e histórico | 100% | 100% | 35% | 100% | 100% | 100% |
| sintomas (sangra, dói, coça) | 100% | 100% | 0,3% | 100% | 100% | 100% |

As colunas base, id_grupo, diagnostico e maligno não têm nenhum valor vazio. Já as colunas prod_* e v8_* só vêm preenchidas nas imagens de teste.

Na base 06, faltam sexo, fototipo e diâmetro em 37,7% das lesões do PAD-UFES-20, e o campo "cresceu/mudou" está vazio em cerca de 20%. O Derm7pt não tem idade nem biópsia, e 24 lesões dele estão sem diagnóstico.

### Problemas e impacto

| Problema | O que encontramos | Impacto |
|---|---|---|
| Sexo escrito de formas diferentes | male, MALE, female, FEMALE, unknown e vazio | male e MALE são contados como grupos separados |
| Local do corpo | 45 grafias diferentes (trunk/Trunk, face/FACE...) | sem uma tabela de-para, a % por região sai errada |
| Idade 0 | 90 imagens (HAM10000, MILK10k e ISIC 2019) | a idade média cai; tratar como ausente |
| Fototipo | só 9,2% das imagens, quase todas de câncer | não dá para analisar a cor da pele |
| Várias fotos da mesma lesão | 49,9% de malignas por imagem x 44,0% por lesão documentada | contar por lesão |
| Unidade que não é lesão | 2.084 fotos da ISIC 2019 sem id de lesão; no Fitzpatrick17k o id_grupo junta fotos parecidas | das 24.323 unidades, só 19.874 são lesões documentadas |
| Bases sem idade, sexo ou local | Derm7pt e Fitzpatrick17k | filtrar antes de comparar |

Também encontramos alguns problemas que não aparecem no dicionário:

- No Fitzpatrick17k, 13 id_grupo misturam fotos com diagnósticos diferentes (um deles tem 51 fotos e 6 diagnósticos), então nessa base o id_grupo não corresponde a uma lesão. Em 9 desses grupos há foto maligna e benigna juntas, e eles ficam como indeterminados até o rótulo ser resolvido.
- No PAD-UFES-20, sexo, fototipo, diâmetro e questionário faltam sempre nas mesmas 712 lesões (ver B14).
- Há 4 lesões do PAD-UFES-20 com diâmetro de 0 mm.
- Há 234 imagens do HAM10000 com local "unknown".
- Em 15 lesões da ISIC 2019, a idade muda de uma foto para outra.
- ISIC 2019, Derm7pt e Fitzpatrick17k não informam biópsia. Se a gente filtrar por biópsia, essas três bases saem inteiras da análise.

## B13 — Distribuição dos fatores em cada base

Fizemos a análise por lesão no recorte conservador do contrato da Engenharia multibase 1.1, com 19.874 lesões documentadas. Ficaram de fora as 2.084 fotos da ISIC 2019 sem id de lesão e o Fitzpatrick17k, em que o id_grupo junta fotos parecidas. O Fitzpatrick17k aparece só no primeiro gráfico, contado por unidade: 1.823 malignas em 2.356 unidades com alvo conhecido, sem as 9 indeterminadas. Ele também não tem idade, sexo nem região, e o Derm7pt não tem idade.

![% de malignas por base](grafico_B13_1_pct_malignas_por_base.png)

![Idade por base](grafico_B13_2_histograma_idade_por_base.png)

![Sexo por base](grafico_B13_3_sexo_por_base.png)

![% de malignas por sexo](grafico_B13_4_pct_malignas_por_sexo.png)

![Região do corpo por base](grafico_B13_5_regiao_por_base.png)

![% de malignas por região](grafico_B13_6_pct_malignas_por_regiao.png)

No HAM10000, ISIC 2019, MILK10k e PAD-UFES-20, as lesões malignas têm idade média entre 63 e 65 anos, e as benignas entre 49 e 51.

**Interpretação:** a % de malignas varia muito entre as bases, de 16% no HAM10000 a 78% no PAD-UFES-20. Essa diferença vem do jeito que cada base foi montada, e não de diferença entre os pacientes. Na faixa de 30 a 44 anos, por exemplo, o HAM10000 tem 5% de malignas e o PAD-UFES-20 tem 56%. Dentro de cada base, porém, o padrão se repete: as malignas aparecem em pacientes mais velhos, um pouco mais em homens (exceto no Derm7pt) e com mais frequência em cabeça e pescoço (no PAD-UFES-20, nos braços). Por isso as comparações precisam ser feitas dentro de cada base.

## B14 — Dados ausentes no PAD-UFES-20

Chamamos de questionário as perguntas sobre fumo, álcool, agrotóxico, histórico de câncer, água encanada e esgoto. Essas perguntas vêm sempre juntas: ou estão todas preenchidas, ou todas vazias.

| Grupo | Lesões | % malignas | Benignas |
|---|---:|---:|---:|
| Com questionário | 1.179 | 91,7% | 98 |
| Sem questionário | 712 | 55,6% | 316 |
| PAD-UFES-20 total | 1.891 | 78,1% | 414 |

Só 98 lesões benignas têm o questionário (63 nevos e 35 lesões queratósicas). Entre os fumantes sobram só 4 lesões benignas, e entre quem usa agrotóxico, 18.

Todos os carcinomas basocelulares e espinocelulares e todos os melanomas têm o questionário. Já das 712 lesões sem questionário, nenhuma passou por biópsia.

**Conclusão:** os dados de hábitos não faltam ao acaso. O questionário foi aplicado quase só nas lesões suspeitas, que foram para biópsia, e por isso a proporção de malignas é bem maior em quem tem o dado. Com tão poucas lesões benignas, não dá para usar as diferenças de fumo, agrotóxico e histórico como fator de risco. No máximo elas servem como hipótese, e sempre com o n informado.
