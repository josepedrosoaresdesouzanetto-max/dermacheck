# DermaCheck • Pedro Netto | B15 a B17

**Projeto Integrador FAP • Engenharia de Dados • Entrega de 21/12/2026**\
[Relatório](01_Relatorio_Final/Relatorio.md) · [PDF](01_Relatorio_Final/Relatorio.pdf) · [PR de revisão](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/5)

A preparação está validada localmente. O indicador solar é uma proposta, sem medição individual ou aceite docente. O escopo é exclusivamente a Pessoa 4. O material complementa a versão 1.1 e não muda seus contratos.

| Pasta | Conteúdo e acesso |
|---|---|
| 01_Relatorio_Final | Parecer e gráficos em Markdown, HTML e PDF. Abra o HTML em um navegador. |
| 02_B15_Base_Analitica | Comparação com o notebook 02. A cópia restrita inclui base_limpa.parquet, uma linha por lesão documentada. |
| 03_B16_Padronizacao | Mapeamento por referência de imagem, idade e sexo. Critério editável em 07. |
| 04_B17_Analises_Comparativas | CSVs por fator e totais. Comece por geral_documentadas.csv. O suplemento detalhado complementares.csv fica restrito. |
| 05_Dicionario_de_Dados | Descrição, tipos lidos, cobertura e categorias. |
| 06_Evidencias_e_Testes | Recibo de hashes dos 11 produtos, escopo dos testes, conferência e matriz de aceite no relatório. |
| 07_Documentacao_Tecnica | Código Python, notebook, verificador independente, regras e referências de controle da 1.1. |
| 08_Instrucoes_de_Integracao | Repasse, critérios para uso e textos para comunicação. |

## Reproduzir

Use Python 3.13, pandas 2.3.3, numpy 2.4.3 e pyarrow 23.0.1. Para reprodução integral no repositório, siga primeiro [o guia da 1.1](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/blob/6fce4997eabe3633e91acf8d0c1bb7eb422e571d/docs/guia_reproducao_multibase.md) com o pacote autorizado e a engenharia HAM. Escolha novos destinos. Os dados originais não são redistribuídos. O ZIP pode ser usado sem o Git para a derivação, desde que os 19 produtos e o manifesto 1.1 já estejam disponíveis.

Na pasta deste README, com o ambiente ativo, ajuste os caminhos de exemplo.

```powershell
$env:DERMACHECK_MULTI_OUT = "C:/caminho/para/entrega-1.1"
$fonte = "C:/caminho/para/DermaCheck_FAP"
python -m pip install pandas==2.3.3 numpy==2.4.3 pyarrow==23.0.1
python 07_Documentacao_Tecnica/pedro.py $env:DERMACHECK_MULTI_OUT ../reproducao_pedro
python 07_Documentacao_Tecnica/auditoria.py $env:DERMACHECK_MULTI_OUT ../reproducao_pedro $fonte
```

Compare o recibo gerado com 06_Evidencias_e_Testes/recibo.json. O notebook é opcional. Abra-o com Jupyter e kernel Python do mesmo ambiente na pasta 07, com a variável de entrada definida. Para simular um critério diferente, copie criterio.json para fora desta pasta, altere versão e mapa, passe `--criterio caminho.json` ao gerador e use outro destino. O verificador e o notebook desta entrega certificam somente a configuração P1 original.

Para a suíte completa, use o checkout do PR 5 com os extras dev e multibase do guia. Na raiz, defina também DERMACHECK_ROOT apontando para o diretório HAM autorizado. Execute `python -m pytest -q` e `python -m ruff check .`. A execução portátil usa `python -m pytest -q -m "not real"`.

## Distribuição

O Git e o ZIP contêm código, análises agregadas e instruções. A base e o suplemento detalhado ficam na pasta local de acesso controlado. Não publique a pasta local inteira. Use os materiais em contexto acadêmico autorizado, respeite as licenças por fonte e não encaminhe registros individuais, mídias ou pacotes de terceiros. Confirme o canal restrito com a coordenação antes do repasse.
