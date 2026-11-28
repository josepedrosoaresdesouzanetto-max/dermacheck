# DermaCheck

O contrato de dados 1.1 incorpora os grupos de particionamento revisados e a auditoria visual das imagens. [Auditoria complementar](docs/auditoria_complementar_final.md) · [Contrato entre módulos](docs/contrato_dados.md)

Projeto Integrador FAP 2026 · Trilha de Análise de Dados

O Módulo 1, sob responsabilidade de Pedro Netto, fornece metadados reconciliados com as imagens de treinamento da HAM10000. A equipe pode reconstruir as bases localmente com os originais obtidos da Harvard. O projeto tem finalidade educacional.

| Integrante / módulo | Ponto de entrada |
|---|---|
| 1 · Engenharia e qualidade | [Reprodução](docs/guia_reproducao.md) e [aceite](docs/aceite.md) |
| 2 · Análise exploratória | `data/processed/lesoes_eda.parquet` |
| 3 · Machine Learning | [Relatório experimental](docs/ml_relatorio_tecnico.md), [reprodução](docs/ml_guia_reproducao.md) e [entrega à equipe](docs/ml_handoff_equipe.md) |
| 4 · Explicabilidade | [Dicionário](docs/dicionario_dados.md) e limites de interpretação |
| 5 · Business Intelligence | `data/processed/lesoes_bi.csv` e contagem distinta de lesões |
| 6 · Documentação | [Relatório técnico](docs/relatorio_tecnico_engenharia.md) e [roteiro](docs/roteiro_apresentacao.md) |

Consulte o [contrato entre módulos](docs/contrato_dados.md), as [condições de uso da HAM10000](docs/fontes_e_licencas.md) e o [guia de colaboração](CONTRIBUTING.md). Os produtos por imagem ficam na máquina de quem executa o pipeline. A pasta de relatórios versiona evidências agregadas.
