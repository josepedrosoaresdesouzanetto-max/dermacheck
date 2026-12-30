# DermaCheck

## Divisão atual do grupo

Os guias de repasse identificam os arquivos de cada cartão e o trabalho acadêmico pendente. [Bruno · B09–B11](docs/repasse/bruno.md) · [Vinicius · B12–B14](docs/repasse/vinicius.md) · [Pedro Netto · B15–B17](docs/repasse/pedro.md) · [Responsabilidades dos sete integrantes e fluxo de PR](CONTRIBUTING.md)

## Engenharia multibase acadêmica

O contrato multibase 1.1 prepara os dados do professor para investigar fatores associados à malignidade. São 42.395 registros de imagens e 24.323 unidades pela definição da planilha. A tabela conservadora por lesão reúne 19.874 unidades. Para BI, some a coluna `n` de `multibase_bi.csv`. Para EDA de fatores, use `multibase_eda.parquet` e apresente denominadores por fonte. Os produtos individuais são gerados localmente a partir dos originais autorizados. A equipe encontrará as tabelas agregadas em `reports/multibase`.

[Homologação do Módulo 1](docs/auditoria_independente_final_modulo1.md) · [Relatório de engenharia](docs/relatorio_engenharia_multibase.md) · [Contrato e grãos](docs/contrato_multibase.md) · [Reprodução](docs/guia_reproducao_multibase.md) · [Esquemas e campos](docs/dicionario_multibase.md)

O contrato de dados 1.1 incorpora os grupos de particionamento revisados e a auditoria visual das imagens. [Auditoria complementar](docs/auditoria_complementar_final.md) · [Contrato entre módulos](docs/contrato_dados.md)

Projeto Integrador FAP 2026 · Trilha de Análise de Dados

O Módulo 1, sob responsabilidade de Pedro Netto, fornece metadados reconciliados com as imagens de treinamento da HAM10000. A equipe pode reconstruir as bases localmente com os originais obtidos da Harvard. O projeto tem finalidade educacional.

| Integrante / módulo | Ponto de entrada |
|---|---|
| 1 · Engenharia e qualidade | [Reprodução](docs/guia_reproducao.md) e [aceite](docs/aceite.md) |
| 2 · Análise exploratória | `data/processed/lesoes_eda.parquet` |
| 3 · Machine Learning | `data/processed/lesoes_ml_metadata.parquet` e regras de agrupamento |
| 4 · Explicabilidade | [Dicionário](docs/dicionario_dados.md) e limites de interpretação |
| 5 · Business Intelligence | `data/processed/lesoes_bi.csv` e contagem distinta de lesões |
| 6 · Documentação | [Relatório técnico](docs/relatorio_tecnico_engenharia.md) e [roteiro](docs/roteiro_apresentacao.md) |

Consulte o [contrato entre módulos](docs/contrato_dados.md), as [condições de uso da HAM10000](docs/fontes_e_licencas.md) e o [guia de colaboração](CONTRIBUTING.md). Os produtos por imagem ficam na máquina de quem executa o pipeline. A pasta de relatórios versiona evidências agregadas.
