# Entregas dos cartões B08–B11

## B08 — Hipóteses a partir dos fatores disponíveis

### Colunas proibidas e colunas de controle

**Colunas proibidas como características do paciente:** `prod_*`, `v8_*`, `particao` e `conduta_medica`.

Essas colunas vêm de predições do modelo de IA ou de condutas médicas posteriores. Portanto, não devem ser usadas como fatores de risco prévios, pois podem introduzir vazamento de informação na análise.

**Colunas de controle:** `base` (estudo de origem), `modalidade` (clínica ou dermatoscópica) e `confirmado_biopsia`.

Essas variáveis podem ser usadas para investigar e controlar possíveis vieses de coleta.

### Hipóteses

| Fator / variável | Hipótese | Direção esperada |
|---|---|---|
| Idade (`idade`) | Pacientes mais velhos apresentam maior frequência de lesões malignas. | Positiva: aumento do risco |
| Exposição solar (`regiao_exposta_ao_sol`) | Lesões em áreas expostas ao sol — como cabeça, pescoço e membros superiores — apresentam maior frequência de malignidade. | Positiva: aumento do risco |
| Sexo (`sexo`) | Pacientes do sexo masculino apresentam proporção ligeiramente maior de malignidade. | Positiva: maior frequência em homens |
| Alteração da lesão (`cresceu`, `mudou`) | Relatos de crescimento ou mudança recente estão associados a maior suspeita de melanoma. | Positiva: alerta clínico |
| Sintomas (`sangra`, `doi`) | Sangramento ou dor na lesão podem indicar maior probabilidade de malignidade. | Positiva: sinal de alerta |

---

## B09 — Mapa das bases de dados

| Arquivo em `02_dados/` | Unidade de cada linha | Número de linhas | Função e uso no projeto |
|---|---:|---:|---|
| `00_base_unica.csv` | Imagem | 42.395 | Base centralizada com metadados, predições da IA e fatores disponíveis. |
| `01_catalogo_imagens.csv` | Imagem | 42.395 | Catálogo de IDs, diagnósticos e divisão entre treino e teste. |
| `02_predicoes_teste.csv` | Imagem de teste | 12.419 | Respostas dos modelos de produção e v8, incluindo probabilidades e scores. |
| `03_historico_treino.csv` | Época de treinamento | 121 | Histórico do treinamento das redes neurais, com loss e AUC. |
| `04_metricas_por_versao.csv` | Versão da IA | 8 | Desempenho consolidado das versões v1 a v8. |
| `05_auditoria_fototipo.csv` | Grupo de pele | 3 | Avaliação do desempenho da IA por fototipo de Fitzpatrick. |
| `06_base_caracteristicas_lesao.csv` | Lesão | 2.902 | Critérios dermatoscópicos do Derm7pt e sintomas do estudo PAD-UFES-20. |

> **Arquivo principal para a análise:** a base organizada por lesão única, identificada por `id_grupo`.

---

## B10 — Perfil das bases de imagens

O conjunto reúne **42.395 fotografias**, provenientes de seis bases públicas internacionais:

1. **HAM10000** — imagens dermatoscópicas da Áustria e da Austrália; apresenta baixa proporção de malignidade (cerca de 16%).
2. **ISIC 2019** — imagens dermatoscópicas de uma amostra ampla de exames dermatológicos.
3. **MILK10k** — imagens clínicas feitas com câmeras comuns ou celulares.
4. **PAD-UFES-20** — imagens clínicas feitas com smartphones no Espírito Santo, Brasil. A proporção de malignidade é alta (cerca de 78%), possivelmente por se tratar de uma amostra de atendimento hospitalar especializado.
5. **Derm7pt** — imagens clínicas e dermatoscópicas com avaliação detalhada de critérios médicos.
6. **Fitzpatrick17k** — imagens clínicas com foco na representatividade de diferentes tons de pele.

> **Consideração para o projeto:** entre as bases descritas, a PAD-UFES-20 é a mais próxima do cenário de uso do DermaCheck — fotografias feitas com celular no Brasil. Ainda assim, sua amostra hospitalar especializada pode não representar a população geral.

![Perfil das Bases de Imagens](grafico_imagens_por_base.png)


---

## B11 — Tamanho da amostra: imagens, lesões e pacientes

### Números da amostra

- **Imagens:** 42.395 fotografias.
- **Lesões únicas (`id_grupo`):** 24.323.
- **Proporção de malignidade:** aproximadamente 45% das lesões.

### Por que analisar por lesão, e não por fotografia?

1. **Evitar contagem duplicada:** uma mesma lesão pode ter duas ou três fotografias, feitas de ângulos diferentes. Se cada foto fosse contada como uma observação independente, lesões com mais imagens teriam peso maior na análise.
2. **Reduzir o risco de vazamento de dados (*data leakage*):** se imagens da mesma lesão fossem distribuídas entre os conjuntos de treino e teste, o modelo poderia reconhecer características já vistas durante o treinamento. Isso poderia inflar artificialmente as métricas de desempenho.

Por isso, as divisões entre treino e teste e as análises estatísticas devem respeitar o agrupamento por `id_grupo`.
