# Integração das entregas • B04 a B31

**Candidato local para revisão da equipe.** Os documentos originais e os commits dos autores permanecem no histórico. O relatório conclusivo revisado incorpora a contribuição da PR nº 7. O material de oito telas é apoio técnico e precisa ser adaptado ao modelo do pitch antes do envio.

## Onde conferir

| Cartões | Material para revisão | Critério de leitura |
|---|---|---|
| B04–B07 | [Negócio, glossário, custos e minidocumento](../01_documentacao/entregas_cartoes_B04_B07.docx) | Texto original de Raíla com revisão de integração. B01–B03 dependem do quadro e da equipe. |
| B08–B11 | [Hipóteses e inventário](../01_documentacao/entregas_cartoes_B08_B11.md) | O diagnóstico define o alvo ou o recorte. Não é preditor. |
| B12–B14 | [Planilha agregada de origem](Analises_B12_B14_tabelas_dinamicas.xlsx) | Preservada. B13 usa a primeira fotografia por lesão documentada. |
| B15–B17 | [Preparação e validação](repasse/pedro.md) | Consenso de campos conhecidos. Validar a proposta anatômica e solar com o professor. |
| B18–B21 | [Notebook](../notebooks/B18-B21.ipynb) | Primeira ocorrência nas 24.323 unidades da 01. Para os detalhes, usar a 04, inclusive casos sem correspondência no catálogo. |
| B22–B26 | [Relatório de modelos](../ENTREGA_GILMAR_B22_B26/ENTREGA_AO_GRUPO_Relatorio_B22_B26.pdf) | AUC pareada por lesão em B22 não é a avaliação por imagem em B26. |
| B27–B30 | [Relatório conclusivo revisado](DermaCheck%20relat%C3%B3rio%20conclusivo.pdf) · [Ranking](ranking_B28.csv) · [Painel](painel_dermacheck.html) | Baixar e abrir o HTML localmente. A planilha de sprints preenchida permanece em ambiente autorizado. |
| B31 | [Apresentação técnica](DermaCheck%20apresenta%C3%A7%C3%A3o.pptx) | Apoio para ensaio. Proposta de divisão abaixo. |

## Regras comuns

1. O alvo do curso inclui pré-malignidade. A parcela positiva é observada na amostra e não representa risco populacional.
2. Por imagem são 21.161/42.395. Por unidade acadêmica são 10.915/24.323 na primeira ocorrência ou 10.911/24.314 no consenso. Nove grupos conflitantes permanecem registrados. Há 8.751/19.874 no recorte documentado. Ao passar de 49,91% a 44,03% mudam tanto a ponderação por fotos quanto a cobertura das fontes.
3. Em B13 e B28–B29, as faixas, o sexo e a região usam a primeira foto nas lesões documentadas. Os denominadores são 18.768, 19.085 e 19.562. Em B15–B17 são 18.762, 19.084 e 19.560 com consenso por campo. O campo de anos válidos em B15 tem 18.753 valores. Não trocar faixas por anos sem explicitar a regra.
4. O ajuste de B22 usa a amostra protegida de treino. Os efeitos de hábitos e sintomas são modelos separados de treino PAD com idade e região. A seleção por questionário pode distorcer as associações. A distribuição de ausências não demonstra como os convites foram feitos.
5. No ranking, ordenar pela diferença absoluta e preservar o sinal. As porcentagens e as OR não têm necessariamente a mesma referência nem o mesmo n. A diferença do tabagismo é 6,5474 pontos, ou 6,5 com uma casa. Não use subtração de porcentagens arredondadas.
6. Separar a experiência acadêmica da validação para atendimentos reais. O estudo não aprova implantação clínica nem comprova uma causa para a diferença por fototipo.

## Reprodução

Executar na raiz, em ambiente com pandas, NumPy, pyarrow e openpyxl. Os dois primeiros caminhos do ranking são arquivos de acesso restrito. A saída contém apenas agregados.

```text
python gerar_grafico_b10.py
python scripts/gerar_ranking_b28.py CAMINHO/00_base_unica.csv CAMINHO/base_limpa.parquet PASTA_DE_SAIDA
python docs/painel_dermacheck.py
```

O CSV usa ponto e vírgula, vírgula decimal e proporções de 0 a 1 em com e sem. O campo diferenca_pp já está em pontos percentuais. Na aba Ranking (entrega), preencher A–H e J–L e manter as fórmulas de I. Não publicar o pacote acadêmico, recortes de pacientes ou planilhas de trabalho com dados individuais.

## B31 • Roteiro sugerido para ensaio

Divisão a pactuar. A equipe pode preparar cinco páginas a partir das oito telas técnicas. Os tempos abaixo somam cinco minutos e são uma sugestão para ensaio. Confirmar o limite oficial.

| Tempo | Sugestão de fala | Conteúdo |
|---|---|---|
| 0:00–0:30 | Raíla | Problema e limites da triagem. O estudo compara associações e erros. |
| 0:30–1:00 | Bruno | Seis fontes, hipóteses e diferença entre foto e unidade. |
| 1:00–1:35 | Pedro | Mostrar as 19.874 lesões, os nove conflitos e a seleção por biópsia. |
| 1:35–2:10 | Fellipe | Comparar idade, coceira e crescimento, explicando por que o tipo de diagnóstico importa. |
| 2:10–2:45 | Vinicius | Contrastar 1.081/1.179 com 396/712. Não atribuir intenção à coleta. |
| 2:45–4:00 | Gilmar | Comparar versões nas mesmas 5.631 imagens, mostrar os 170 melanomas não sinalizados por imagem e os 43 negativos V–VI da auditoria separada. |
| 4:00–5:00 | Julio | Resumir recomendações, limitações e a necessidade de validação independente. |

**Para as cinco páginas**, agrupar problema, dados, fatores e seleção, desempenho e equidade, recomendações. Conferir o texto do modelo oficial antes de definir os títulos. No slide técnico 2, mencionar mudança de cobertura além das repetições. No 5, falar em associação com preenchimento. No 7, limitar a conclusão aos grupos da auditoria Fitzpatrick17k.

### Perguntas para o ensaio

- **Por que duas porcentagens para idade?** B19 inclui grupos técnicos. B29 mostra só lesões documentadas, com primeira fotografia. A população mudou.
- **A biópsia aumenta o risco?** A comparação seleciona outro conjunto, de apenas três fontes. Não mede efeito do exame.
- **O melhor fator vira uma regra?** Não. O ranking é descritivo e combina denominadores diferentes.
- **O modelo mais recente deve substituir o atual?** Neste teste pareado, o atual encaminha 635 de 805 imagens de melanoma e o v8, 616. Isso não valida uso clínico.
- **Por que não pedir os sete critérios ao usuário?** Eles exigem avaliação de estruturas dermatoscópicas.

A equipe ainda deve confirmar falas, cronometrar o ensaio, validar a versão do pitch e registrar a entrega nos canais oficiais.
