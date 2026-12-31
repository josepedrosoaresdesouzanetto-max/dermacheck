# Dados e hipóteses • B08 a B11

**Bruno Miranda** · Revisão de integração com a multibase 1.1

## B08 • O que queremos explicar

Investigamos quais características se associam ao alvo `maligno` na amostra. O pacote inclui câncer e pré-câncer, inclusive `akiec`. A classe detalha o desfecho e delimita recortes. Não usamos diagnóstico, nome, detalhamento, `prod_*`, `v8_*`, predições, escores de modelo ou `conduta_medica` (arquivo 06) para antecipar o próprio alvo. Identificadores e `particao` servem ao agrupamento e à avaliação. **Controles** incluem `base`, `modalidade`, `confirmado_biopsia` e, quando disponível, `tipo_confirmacao`. A confirmação é posterior à foto.

### Hipóteses principais do B07

| Fator | Contraste e direção esperada | Por que testar |
|---|---|---|
| H1 · `idade_valida` | Mais positivos com ≥ 60 anos que abaixo de 40 | A composição por idade pode variar com a seleção. Calcular pelos anos, pois 30–44 atravessa o corte. |
| H2 · `regiao_corpo` | Mais na cabeça e pescoço que no tronco | A localização aproxima diferenças de exposição solar sem medi-la. |
| H3 · `sexo_pad` | Mais no masculino que no feminino | Comparar a composição por sexo e idade dentro de cada fonte. |
| H4 · `lesao_cresceu` | Mais melanomas com crescimento que sem, somente entre mel e nv | A evolução pode diferenciar essas classes. A direção no conjunto pode mudar. |
| H5 · `lesao_sangra` | Mais positivos com sangramento que sem, na PAD | Um sintoma observável pode se associar à seleção para avaliação. |

### Explorações secundárias

Cada comparação é separada. Para respostas binárias, comparar Sim com Não e excluir ausentes apenas daquele contraste. Relatar positivos, n e cobertura. São hipóteses e não conclusões de causa.

- **Perfil.** Verificar aumento por `faixa_etaria` e maior fração em I–II que V–VI para `grupo_fototipo` derivado de `fototipo`. A cobertura de fototipo se limita à PAD e à Fitzpatrick17k.
- **Lesão.** Na PAD, testar fração maior com cada um de `lesao_mudou`, `lesao_doi`, `lesao_coca` e `lesao_elevada`. Avaliar aumento com cada diâmetro (`diametro_1_mm`, `diametro_2_mm`) sem contar os dois como casos separados.
- **Hábitos e histórico.** Testar separadamente fração maior com `fuma`, `bebe_alcool`, `usa_agrotoxico`, `historico_cancer_pele` e `historico_cancer`. O questionário PAD seleciona um subconjunto e o histórico de pele difere do geral.
- **Contexto.** Explorar se a ausência de água e de esgoto (`tem_agua_encanada`, `tem_rede_esgoto`) acompanha maior fração entre os avaliados. Para `origem_pai` e `origem_mae`, comparar separadamente cada categoria com a mais frequente, sem direção prévia fundamentada. Não inferir predisposição a partir de origem ou infraestrutura.

## B09 • Mapa de 02_dados

| CSV | Unidade | Linhas | Chave observada | Uso |
|---|---|---:|---|---|
| `00_dicionario_de_dados.csv` | Campo de arquivo | 180 | `arquivo,coluna` | Dicionário |
| `00_base_unica.csv` | Imagem | 42.395 | `base,id_imagem` | Fatores e alvo antes do agrupamento |
| `01_catalogo_imagens.csv` | Imagem | 42.395 | `base,id_imagem` | Catálogo e partição |
| `02_predicoes_teste.csv` | Predição | 12.419 | `modelo,base,id_imagem` | Uma imagem pode aparecer em mais de um modelo |
| `03_historico_treino.csv` | Época | 121 | `modelo,execucao,epoca` | Curvas de treinamento |
| `04_metricas_por_versao.csv` | Versão e recorte | 33 | `versao,recorte` | Desempenho resumido |
| `05_auditoria_fototipo.csv` | Grupo auditado | 8 | `modelo,conjunto,grupo_fototipo` | Equidade |
| `06_base_caracteristicas_lesao.csv` | Registro de lesão | 2.902 | `base,id_lesao` | PAD e Derm7pt, incluindo casos sem imagem no catálogo |

Para a pergunta de fatores, use a base 00 **após** formar uma linha por unidade ou a planilha 01 com sua regra declarada. Junte 00 e 01 por base e imagem. Filtre o modelo antes de associar 02. Para resumir a PAD, extraia a lesão de `id_imagem`, sem tratar `id_grupo` de paciente como lesão. Relacione 06 pela chave de lesão quando existir correspondência.

| Planilha em 05_planilhas_formatadas | Origem e finalidade |
|---|---|
| 01_fatores_cancer_por_lesao.xlsx | 00 agrupado, com primeira ocorrência. Perfis de unidades e fatores PAD. |
| 02_desempenho_do_modelo.xlsx | 02 a 05. Predições, histórico, versões e auditoria. |
| 03_base_completa_por_imagem.xlsx | 00. Conferência por imagem. |
| 04_caracteristicas_da_lesao.xlsx | 06. Sintomas PAD e critérios Derm7pt. |

## B10 • Perfil por referência de imagem

| Fonte | Clínica | Dermatoscopia | Total | Positivas | % positivas |
|---|---:|---:|---:|---:|---:|
| derm7pt | 983 | 983 | 1.966 | 582 | 29,60% |
| fitzpatrick17k | 2.494 | 0 | 2.494 | 1.924 | 77,15% |
| ham10000 | 0 | 10.015 | 10.015 | 1.954 | 19,51% |
| isic2019 | 0 | 15.316 | 15.316 | 7.386 | 48,22% |
| milk10k | 5.153 | 5.153 | 10.306 | 7.496 | 72,73% |
| pad_ufes20 | 2.298 | 0 | 2.298 | 1.819 | 79,16% |
| **Total** | **10.928** | **31.467** | **42.395** | **21.161** | **49,91%** |

![Referências de imagem por fonte](../docs/grafico_imagens_por_base.png)

A PAD-UFES-20 é a aproximação mais direta do uso por celular no Brasil. A MILK10k permite contrastar modalidades, mas suas duas fotos por unidade não são observações independentes. Na Derm7pt, 983 pares também pesam duas vezes ao contar imagens.

## B11 • Denominadores e repetição

| Base | Unidades | Imagens por unidade | Máximo | Positivas / alvos conhecidos |
|---|---:|---:|---:|---:|
| derm7pt | 983 | 2,00 | 2 | 291 / 983 |
| fitzpatrick17k | 2.365 | 1,05 | 51 | 1.823 / 2.356 |
| ham10000 | 7.470 | 1,34 | 6 | 1.169 / 7.470 |
| isic2019 | 6.461 | 2,37 | 31 | 2.403 / 6.461 |
| milk10k | 5.153 | 2,00 | 2 | 3.748 / 5.153 |
| pad_ufes20 | 1.891 | 1,22 | 6 | 1.477 / 1.891 |

A ISIC tem a maior média. O máximo de 51 é de um **grupo técnico** Fitzpatrick17k. Não prova 51 fotos da mesma lesão. O identificador derivado `(base, unidade_id)` separa fontes. Na PAD há 2.298 fotos, 1.891 lesões e 1.373 pacientes identificáveis.

- **Por imagem**, 21.161/42.395 = 49,91%. Cada foto contribui uma vez.
- **Planilha do curso**, 10.915/24.323 = 44,88% pela primeira ocorrência.
- **Consenso multibase**, 10.911/24.314 = 44,88%. Nove grupos Fitzpatrick17k de alvo conflitante continuam na base, sem entrar nessa fração.
- **Lesões documentadas**, 8.751/19.874 = 44,03%. Excluem-se 2.365 grupos técnicos Fitzpatrick17k e 2.084 unidades ISIC sem identidade de lesão comprovada.

A diferença entre imagem e consenso é **5,04 pontos percentuais**, calculada antes de arredondar. Ela combina ponderação por fotografias e exclusão de conflitos. O agrupamento reduz o peso das repetições. Para validar modelos também é preciso separar vínculos de lesão e paciente entre partições.

Fontes internas • [Contagens por classe](../reports/multibase/classes.csv) · [Granularidade](../reports/multibase/homologacao_cartoes/b11_graos.csv) · [Engenharia](../docs/relatorio_engenharia_multibase.md)
