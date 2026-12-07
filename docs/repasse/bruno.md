# Bruno · B09 a B11

A responsabilidade atual de Bruno abrange B08–B11. Este repasse cobre os insumos de engenharia já disponíveis para B09–B11. No quadro do grupo, registre o link da tabela usada, sua versão e o denominador do gráfico.

| Cartão | Material pronto e validação | Entrega que cabe a Bruno |
|---|---|---|
| B09 · mapa dos arquivos | O inventário fixa hashes de 56 originais. O relatório lista os oito CSVs centrais com grão e uso. A reconciliação confere oito espelhos CSV e as multiplicidades de IDs nas quatro abas principais. | Anexar o mapa e apresentar quais arquivos respondem à pergunta por lesão e como as planilhas se ligam às fontes. |
| B10 · perfil das imagens | A tabela de classes contém contagens revalidadas por base, modalidade, diagnóstico e alvo. | Produzir o gráfico de imagens por base, mostrar a proporção positiva, explicar as modalidades e contextualizar a aquisição por celular no PAD. |
| B11 · tamanho da amostra | O anexo SQL combina imagens, positivas, unidades, alvos conhecidos, positivas por unidade, média e máximo de fotos. As contagens foram confrontadas com os Parquets. | Anexar as respostas com numeradores e denominadores e explicar por que uma lesão com várias fotos pesa mais na análise por imagem. |

**B09.** Comece pela tabela de entradas do [relatório técnico](../relatorio_engenharia_multibase.md). A chave de imagem é (base, id_imagem). Predições acrescentam modelo à chave. Detalhes de lesão ligam-se por (base, unidade_id). No PAD, id_grupo do catálogo identifica o paciente. Consulte o [inventário 1.1](../../reports/multibase/inventario_1_1.json), a [reconciliação](../../reports/multibase/reconciliacao.json) e os [esquemas](../../reports/multibase/esquemas.csv).

**B10.** Na [tabela de classes](../../reports/multibase/classes.csv), some n por base e modalidade para obter imagens. Dentro de cada base, divida a soma de n com maligno verdadeiro pela soma de n da base. Registre no gráfico que o denominador conta imagens do recorte acadêmico.

**B11.** No [anexo de grãos](../../reports/multibase/homologacao_cartoes/b11_graos.csv), compare positivas_imagem/imagens com positivas_unidade/alvos_conhecidos. No [perfil](../../reports/multibase/perfil.csv), pacientes_pad só permite contar pessoas no PAD. Há 42.395 referências de imagem, 24.323 unidades acadêmicas e 19.874 lesões documentadas na EDA. O PAD tem 1.891 lesões em 1.373 pacientes identificáveis. As unidades acadêmicas incluem 2.365 grupos de quase duplicatas Fitzpatrick17k e 2.084 grupos ISIC identificados pela própria imagem. A documentação registra os denominadores por fonte. [Homologação, seções 7–8](../auditoria_independente_final_modulo1.md)
