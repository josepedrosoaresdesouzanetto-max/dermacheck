# Equivalência diagnóstica da versão 1.0

| Código original HAM | Código acadêmico | Alvo maligno do curso |
|---|---|---|
| akiec | akiec | verdadeiro |
| bcc | bcc | verdadeiro |
| bkl | bkl | falso |
| df | df | falso |
| mel | mel | verdadeiro |
| nv | nv | falso |
| vasc | vasc | falso |
| Sem classe própria na HAM | scc | verdadeiro |

A verificação por imagem compara o diagnóstico do CSV original da HAM e o do catálogo. SCC é uma categoria adicional do pacote, sem conversão retrospectiva de akiec em SCC. A inclusão de akiec no alvo positivo é uma convenção operacional do curso.

No PAD o gerador documenta ACK → akiec, BCC → bcc, MEL → mel, NEV → nv, SCC → scc e SEK → bkl. No Derm7pt há diagnósticos originais detalhados e casos fora das classes aceitas. Em MILK a tabela por imagem preserva diagnostico_detalhado sempre que fornecido. No ISIC e Fitzpatrick o pacote oferece classes já harmonizadas. As distribuições observadas por origem e modalidade permitem verificar quais classes têm suporte em cada fonte. [Classes observadas](../reports/multibase/classes.csv)
