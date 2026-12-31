# DermaCheck

**Projeto em andamento** · Projeto Integrador FAP 2026 · Análise de Dados · Turma 06 · Grupo 01

Quais características do paciente e da lesão estão associadas à malignidade? Quantas imagens de melanoma deixam de ser encaminhadas pela triagem automatizada? O grupo investiga essas perguntas com dados de seis bases e compara os resultados por origem, modalidade de imagem e fototipo.

[Equipe](#equipe) · [Dados](#dados) · [Resultados](#resultados) · [Como reproduzir](#como-reproduzir) · [Testes no GitHub](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/actions/workflows/quality.yml)

| Bases | Referências de imagens | Unidades acadêmicas | Lesões documentadas |
|---:|---:|---:|---:|
| 6 | 42.395 | 24.323 | 19.874 |

> **Uso acadêmico.** O alvo positivo inclui condições pré-malignas, conforme a definição do projeto. Os resultados descrevem as amostras estudadas. Não estimam o risco individual nem orientam decisões clínicas.

## Equipe

Os cartões indicam a divisão de responsabilidades. Os links mostram o material publicado por cada integrante. A revisão coletiva continua aberta.

| Imagem | Integrante | Cartões | Contribuição registrada | Material |
|:---:|---|---|---|---|
| [<img src="https://avatars.githubusercontent.com/u/294330798?v=4&amp;s=96" width="48" alt="Perfil de Raíla">](https://github.com/raillaaraujoo1999-hub) | [Raíla](https://github.com/raillaaraujoo1999-hub) | B01–B07 | Descreveu o objetivo e os limites da triagem, organizou o glossário, analisou os impactos dos falsos positivos e negativos e estruturou o minidocumento do projeto (B04–B07). | [Documento revisado](01_documentacao/entregas_cartoes_B04_B07.docx) |
| [<img src="https://avatars.githubusercontent.com/u/184715634?v=4&amp;s=96" width="48" alt="Perfil de Bruno Miranda">](https://github.com/brunomiranda1709) | [Bruno Miranda](https://github.com/brunomiranda1709) | B08–B11 | Formulou hipóteses, mapeou as seis bases e definiu como contar imagens, lesões e pacientes. | [Inventário e hipóteses](01_documentacao/entregas_cartoes_B08_B11.md) · [Gráfico](docs/grafico_imagens_por_base.png) |
| [<img src="https://avatars.githubusercontent.com/u/68816267?v=4&amp;s=96" width="48" alt="Perfil de Vinicius de Melo Silva">](https://github.com/vinicius-melo) | [Vinicius de Melo Silva](https://github.com/vinicius-melo) | B12–B14 | Analisou inconsistências, dados ausentes, perfis por fonte e o preenchimento dos questionários da PAD-UFES-20. | [Análises](docs/cartoes_B12_B14.md) · [Planilha](docs/Analises_B12_B14_tabelas_dinamicas.xlsx) |
| [<img src="https://avatars.githubusercontent.com/u/274739934?v=4&amp;s=96" width="48" alt="Perfil de Pedro Netto">](https://github.com/josepedrosoaresdesouzanetto-max) | [Pedro Netto](https://github.com/josepedrosoaresdesouzanetto-max) | B15–B17 | Integrou as seis bases, padronizou os dados por lesão e comparou os casos por fonte e biópsia. Validou os dados e integrou as entregas no GitHub. | [Engenharia](docs/relatorio_engenharia_multibase.md) · [Relatório em PDF](ENTREGA_FINAL_PEDRO_B15_B16_B17/01_Relatorio_Final/Relatorio.pdf) |
| [<img src="https://avatars.githubusercontent.com/u/125520455?v=4&amp;s=96" width="48" alt="Perfil de Fellipe Diniz">](https://github.com/FellipeTNDiniz) | [Fellipe Diniz](https://github.com/FellipeTNDiniz) | B18–B21 | Comparou grupos de diagnósticos, fatores do paciente, sintomas e hábitos. Avaliou os critérios dermatoscópicos e o escore de sete pontos. | [Notebook](notebooks/B18-B21.ipynb) |
| [<img src="https://avatars.githubusercontent.com/u/258703145?v=4&amp;s=96" width="48" alt="Perfil de Gilmar José da Silva Júnior">](https://github.com/marjunior182) | [Gilmar José da Silva Júnior](https://github.com/marjunior182) | B22–B26 | Publicou as regressões logísticas, as comparações por diagnóstico e a avaliação da triagem por fonte, fototipo e versão. | [Relatório](ENTREGA_GILMAR_B22_B26/ENTREGA_AO_GRUPO_Relatorio_B22_B26.pdf) · [Código e tabelas](ENTREGA_GILMAR_B22_B26/) |
| [<img src="https://avatars.githubusercontent.com/u/134234797?v=4&amp;s=96" width="48" alt="Perfil de Julio Cezar">](https://github.com/juliocezar2310) | [Julio Cezar](https://github.com/juliocezar2310) | B27–B31 | Preparou a revisão crítica, o painel, o relatório e a apresentação. | [Síntese e roteiro](docs/alinhamento_entrega.md) · [PR nº 7](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/7) |

**Próximas etapas**

- **B16** — Validar com o professor a [proposta de 15 regiões anatômicas e o indicador de exposição solar potencial](docs/repasse/pedro.md). O local da lesão não mede a exposição individual.
- **B28–B31** — Conferir a aba do ranking no ambiente autorizado, validar as falas e ensaiar o pitch. [Ranking agregado](docs/ranking_B28.csv) · [Painel para baixar](docs/painel_dermacheck.html) · [Roteiro](docs/alinhamento_entrega.md)

## Dados

Uma lesão pode aparecer em várias fotografias. Na PAD-UFES-20, por exemplo, **2.298 imagens correspondem a 1.891 lesões de 1.373 pacientes identificáveis**. A escolha do denominador muda a interpretação dos resultados.

| Fonte | Imagens | Unidades acadêmicas | Lesões documentadas |
|---|---:|---:|---:|
| ISIC 2019 | 15.316 | 6.461 | 4.377 |
| MILK10k | 10.306 | 5.153 | 5.153 |
| HAM10000 | 10.015 | 7.470 | 7.470 |
| Fitzpatrick17k | 2.494 | 2.365 | — |
| PAD-UFES-20 | 2.298 | 1.891 | 1.891 |
| Derm7pt | 1.966 | 983 | 983 |
| **Total** | **42.395** | **24.323** | **19.874** |

A contagem acadêmica inclui 2.084 registros da ISIC 2019 sem identificador de lesão e 2.365 agrupamentos técnicos da Fitzpatrick17k. Esses dois conjuntos ficam fora da análise por lesão documentada. O traço indica que não foi possível comprovar essa unidade de análise na fonte.

[Perfil das bases](reports/multibase/perfil.csv) · [Contrato multibase 1.1](docs/contrato_multibase.md) · [Dicionário](docs/dicionario_multibase.md) · [Auditoria dos dados](docs/auditoria_independente_final_modulo1.md)

## Resultados

### Como a seleção dos casos altera a comparação

Entre as 19.874 lesões documentadas, 8.751 tinham alvo positivo (**44,03%**). Entre as 9.074 com biópsia confirmada, foram 5.873 (**64,72%**). Apenas três fontes contribuíram para esse segundo recorte. Por isso, a diferença entre os percentuais não pode ser atribuída à biópsia.

![Proporção de alvos positivos por base. Há dados de biópsia confirmada apenas para HAM10000, MILK10k e PAD-UFES-20.](docs/imagens/alvos-positivos-por-base.svg)

[Consultar numeradores e denominadores por fonte](ENTREGA_FINAL_PEDRO_B15_B16_B17/04_B17_Analises_Comparativas/geral_documentadas.csv)

### O que os modelos mostram

**Regressão logística do projeto.** Nas mesmas 2.630 lesões de teste, o modelo com idade, sexo e região anatômica atingiu AUC de 0,788. A origem dos dados, sozinha, atingiu 0,796. Ao combinar os quatro fatores, a AUC chegou a 0,870. Esse resultado mostra por que é importante comparar as fontes separadamente. [Resultados do B22](ENTREGA_GILMAR_B22_B26/B22_AUC.csv)

**Triagem por imagem.** A equipe comparou as previsões fornecidas pelo professor para as versões de produção e v8 nas mesmas 5.631 imagens de teste.

| Indicador | Produção | Candidato v8 |
|---|---:|---:|
| AUC | 0,944 | 0,936 |
| Sensibilidade | 90,8% | 90,2% |
| Especificidade | 82,2% | 80,6% |
| Imagens de melanoma encaminhadas | 635 de 805 | 616 de 805 |

A versão de produção deixou de encaminhar **170 das 805 imagens de melanoma**. Os 90,8% de sensibilidade se referem ao conjunto de diagnósticos positivos, que inclui outras classes além do melanoma. [Comparação pareada](ENTREGA_GILMAR_B22_B26/B26_pareado.csv) · [Análise por fototipo](ENTREGA_GILMAR_B22_B26/B25_fototipos.csv)

O [experimento de classificação em sete classes na HAM10000](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/1) permanece em rascunho, separado da análise de triagem da `main`.

## Como reproduzir

### Verificar o código sem os dados individuais

Na raiz do repositório, com Python 3.13 e PowerShell, execute os mesmos testes portáteis usados pela [integração contínua](.github/workflows/quality.yml).

```powershell
py -3.13 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -c requirements-lock.txt -e ".[dev,multibase]"
& $py -m ruff check .
& $py -m pytest -m "not real" -q
```

### Reproduzir as análises com acesso autorizado

1. **Preparar a HAM10000.** Consulte as [condições de uso](docs/fontes_e_licencas.md). No ambiente acima, siga o [guia da base de referência](docs/guia_reproducao.md) até a etapa `dermacheck all`. Deixe os testes completos para o fim.
2. **Integrar as seis fontes.** Use a `main` atualizada em vez da branch antiga indicada no [guia multibase](docs/guia_reproducao_multibase.md). Informe os caminhos do pacote acadêmico e da HAM10000 e escolha um destino novo para cada execução.
3. **Gerar a base por lesão.** Execute a [preparação B15–B17](ENTREGA_FINAL_PEDRO_B15_B16_B17/README.md) e compare os hashes com o [recibo](ENTREGA_FINAL_PEDRO_B15_B16_B17/06_Evidencias_e_Testes/recibo.json).
4. **Rever os recortes e os critérios dermatoscópicos.** Execute o [notebook B18–B21](notebooks/B18-B21.ipynb) em ambiente Jupyter com as planilhas 01 e 04 do pacote acadêmico no diretório de execução. Instale também `scikit-learn` e `Jinja2` nesse ambiente.
5. **Reproduzir a avaliação.** Siga as [instruções B22–B26](ENTREGA_GILMAR_B22_B26/Como_reproduzir.txt) para recalcular as métricas e verificar os resultados.

Com `DERMACHECK_ROOT` e `DERMACHECK_MULTI_OUT` definidos conforme o guia multibase, execute `& $py -m pytest -q` para incluir os testes com dados reais.

## Uso dos dados e colaboração

Consulte a [política de segurança e revisão de arquivos](SECURITY.md) antes de enviar alterações ou relatar uma exposição.

O repositório reúne código, documentação e resultados agregados. Mantenha as imagens, a base individual, as previsões por imagem e as listas de erros identificáveis no ambiente autorizado. Respeite as condições de uso de cada fonte.

Para contribuir, consulte o [fluxo de colaboração](CONTRIBUTING.md), crie uma branch a partir da `main` e identifique no pull request os cartões envolvidos, os dados utilizados e os testes realizados.
