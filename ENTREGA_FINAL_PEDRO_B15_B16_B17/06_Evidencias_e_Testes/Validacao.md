# Verificação independente • Pessoa 4

## Estado de referência

As sete branches originais foram verificadas pelo SHA remoto. A integração parte do repasse já publicado. A branch de Pedro adiciona arquivos próprios, sem editar arquivos preexistentes.

| Branch original | SHA curto | Relação |
|---|---|---|
| main | a3c5c6f | Linha de referência, sem merge |
| audit/complementar | 36e3e15 | Registro anterior |
| feature/data-engineering | e2f8f21 | Engenharia histórica |
| feature/integracao-seis-bases | 6fce499 | PR 2 aberto para main |
| docs/repasse-b09-b17 | 3489221 | PR 3 aberto para a integração, base do PR 5 |
| feature/cartoes-b08-b11-bruno | 2904bba | Fora do escopo |
| feature/machine-learning | 787b088 | Fora do escopo |

Os PRs 2 e 3 apareceram como integráveis na consulta. O PR 5 depende dessa cadeia. Revisão e ordem de integração ficam com os responsáveis pelo repositório. O material histórico permanece acessível. Este repasse substitui apenas a descrição anterior do estágio de B15 a B17, sem editar o guia compartilhado.

## Execução de 21/12/2026

1. Conferência dos 56 originais com SHA-256. Reconstrução do pipeline multibase com o pacote acadêmico e os insumos HAM autorizados. Os 19 hashes coincidiram com a referência da versão 1.1.
2. Derivação a partir da entrega original e da reconstruída. Os 11 hashes no recibo e os próprios recibos coincidiram. SHA-256 do recibo em ambas as execuções, `b534bc101c9f6dcf2cff60a836f703ed76f468f13fdc631a6ad242cd91472b0a`. Nenhuma exclusão das unidades acadêmicas no quadro amplo.
3. Cálculo pandas confrontado com SQLite, leitura posterior dos CSVs e Parquet e conferência independente por filtros, sem importar o gerador. Os 257 estratos históricos e 14 totais amplos foram comparados por chave ou linha com as referências versionadas. O teste adicional percorreu 422 + 440 + 1.367 linhas e os dois quadros de 14 totais. Os percentuais têm tolerância absoluta de 1e-10 ponto percentual.
4. O primeiro ensaio mostrou booleanos no CSV para algumas somas de um caso. A coluna de cálculo passou a inteiro anulável, preservando alvos desconhecidos. A recontagem final e o teste de regressão de filtros passaram. A regra não altera a versão 1.1.
5. Testes no checkout de trabalho com os dados reais. 78 anteriores mais 17 novos, 95 aprovados, sem falha ou pulo. Desses, 17 exigem dados locais. Execução portátil separada com 78 aprovados e 17 desmarcados. Os totais portáteis e anteriores coincidem por acaso. Testes em tests/test_pedro_b15_b17.py, incluindo casos desconhecidos, ambiguidade, integridade, denominadores e reprodução. Ruff passou. Notebook executado localmente com checagem do recibo, sem erros nas três células de código.
6. [CI inicial do envio](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/actions/runs/50753795459) e [do PR](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/actions/runs/50753974617) concluídos com sucesso. [Estado atualizado do PR 5](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/5/checks). A CI não acessa produtos individuais.

## Limites da entrega

As categorias propostas não constituem medição individual. O comparativo técnico dos fatores de fonte específica não inclui interpretações clínicas, rankings ou ajustes. O suplemento restrito inclui categorias raras e permanece local. Aprovação docente, eventual exigência de execução no Colab, pasta de repasse, anexação ao Trello e confirmação de leitura não foram inferidas da existência dos produtos.

Os diretórios 02 a 04 são relativos à pasta da entrega. A verificação de recebimento deve usar os hashes de recibo.json, com a ressalva de que dois produtos são gerados apenas no ambiente autorizado.
