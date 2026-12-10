# 🛡️ Entregas do Guardião dos Dados e Hipóteses (Pessoa 2 - Bruno)
*Documentação técnica revisada e alinhada com a Integração Multibase 1.1*

---

## 📌 [B08] Hipóteses e Definição das Variáveis

### 1. Definição do Alvo e Regras de Negócio
* **Variável Dependente (Alvo):** `maligno` (indica se a lesão é maligna ou benigna).
* **Colunas Proibidas (Vazamento de Informação / Data Leakage):** Nomes de diagnósticos, diagnósticos diretos, predições de modelos (`prod_*`, `v8_*`) e `conduta_medica`. *Motivo: Revelam direta ou indiretamente o desfecho clínico, gerando métricas de IA artificialmente infladas.*
* **Colunas de Controle:** `base` (estudo de origem), `modalidade` (clínica vs. dermatoscópica) e `confirmado_biopsia`. *Servem para isolar vieses de coleta e metodologia.*
* **Nota sobre Exposição Solar:** A localização anatômica é tratada como uma **aproximação/proxy anatômica**, pois não dispomos de medição clínica direta do tempo de exposição solar individual dos pacientes.
* **Linguagem Observacional:** As análises avaliam **associações estatísticas** e diferenças de frequência no estudo observacional, sem afirmar causalidade direta.

### 2. Tabela de Formulação das Hipóteses
| Variável Explicativa | Desfecho (`maligno`) | Grupo de Referência | Direção Esperada | Justificativa Acadêmica |
| :--- | :--- | :--- | :---: | :--- |
| **`idade_valida` / `faixa_etaria`** | Frequência de Malignidade | Pacientes Jovens (<40 anos) | **Positiva (+)** | O acúmulo de mutações genéticas e exposição UV ao longo da vida aumenta a frequência de câncer em idades mais avançadas. |
| **`local_pad` (Proxy Solar)** | Frequência de Malignidade | Áreas não expostas (Tronco/Outros) | **Positiva (+)** | Regiões com maior exposição solar crônica (Cabeça/Pescoço, Membros Sup.) apresentam maior densidade de lesões malignas. |
| **`sexo_pad`** | Frequência de Malignidade | Feminino | **Positiva (+)** | Diferenças comportamentais de proteção solar e busca tardia por atendimento em populações masculinas. |
| **`lesao_cresceu`** | Frequência de Melanoma | Lesão sem crescimento reportado | **Positiva (+)** | Crescimento rápido é um dos critérios clínicos clássicos (regra ABCDE) associado à fase proliferativa do melanoma. |
| **`lesao_mudou`** | Frequência de Malignidade | Lesão estável | **Positiva (+)** | Alterações na cor, borda ou assimetria refletem instabilidade celular na lesão. |
| **`lesao_sangra` / `lesao_doi`** | Frequência de Malignidade | Lesão assintomática | **Positiva (+)** | Ulceração e sintomas locais são sinais de alerta clínico para carcinomas ou melanomas avançados. |

---

## 📌 [B09] Inventário e Mapeamento dos Arquivos de Dados

| Arquivo (`02_dados/`) | Granularidade (1 linha representa) | N.º Registros | Chaves e Relacionamentos | Função e Limitações no Projeto |
| :--- | :--- | :---: | :--- | :--- |
| **`00_dicionario_de_dados.csv`** | 1 Variável/Coluna | **180** | `nome_coluna` | Metadados com descrições, tipos e restrições de todas as colunas da base. |
| **`00_base_unica.csv`** | 1 Referência de Imagem | **42.395** | `isic_id`, `(base, unidade_id)` | Base centralizada consolidando metadados, predições da IA e fatores. |
| **`01_catalogo_imagens.csv`** | 1 Referência de Imagem | **42.395** | `isic_id`, `base` | Catálogo com IDs das fontes, diagnósticos brutos e partição treino/teste. |
| **`02_predicoes_teste.csv`** | 1 Combinação Imagem x Modelo | **12.419** | `isic_id`, `modelo_id` | Respostas dos modelos com probabilidades. *Limitação: Múltiplas linhas por imagem devido a vários modelos.* |
| **`03_historico_treino.csv`** | 1 Época de Treinamento | **121** | `epoca`, `versao_modelo` | Registro de perda (loss) e AUC ao longo do treinamento das redes neurais. |
| **`04_metricas_por_versao.csv`** | 1 Métrica por Versão/Subconjunto | **33** | `versao_modelo` (6 versões) | Avaliação consolidada de métricas (Acurácia, Sensibilidade, AUC) das versões v1 a v8. |
| **`05_auditoria_fototipo.csv`** | 1 Métrica por Fototipo/Grupo | **8** | `fototipo_fitzpatrick` | Avaliação da performance do modelo por cor de pele para auditoria de equidade. |
| **`06_base_caracteristicas_lesao.csv`**| 1 Lesão (PAD-UFES-20 / Derm7pt) | **2.902** | `unidade_id` | Atributos detalhados dos 7 critérios dermatoscópicos (Derm7pt) e sintomas clínicos. |

---

## 📌 [B10] Perfil das Bases e Distribuição das Imagens

* **Total de Referências de Imagens Integradas:** **42.395 imagens** distribuídas entre 6 bases públicas internacionais.
* **Composição por Base Científica:**
  1. **ISIC 2019:** 15.316 imagens (Dermatoscópicas, repositório internacional).
  2. **MILK10k:** 10.306 imagens *(5.153 fotografias clínicas + 5.153 imagens dermatoscópicas)*.
  3. **HAM10000:** 10.015 imagens (Dermatoscópicas, Áustria/Austrália).
  4. **Fitzpatrick17k:** 2.494 imagens selecionadas (Fotografias clínicas com foco em tons de pele).
  5. **PAD-UFES-20:** 2.298 imagens (Fotografias clínicas de smartphone coletadas no Espírito Santo/Brasil).
  6. **Derm7pt:** 1.966 imagens (Par de imagens clínicas e dermatoscópicas com avaliação dos 7 pontos).

![Perfil das Bases Integradas](grafico_imagens_por_base.png)

> **💡 Relevância para o App:** A base **PAD-UFES-20** e o segmento clínico da **MILK10k** são os que melhor representam o cenário real de uso do aplicativo DermaCheck (fotos de celular).

---

## 📌 [B11] Unidade de Análise, Identificadores e Denominadores

### 1. Hierarquia da Amostra Multibase
* **42.395** Referências de Imagens.
* **24.323** Unidades Acadêmicas Agrupadas.
* **19.874** Lesões Documentadas no Recorte Conservador.
* **1.891** Lesões em **1.373** Pacientes Identificáveis (na base PAD-UFES-20).

### 2. Identificação das Lesões (Chave Composta)
Para evitar inconsistências entre bases (onde na PAD-UFES-20 o identificador original correspondia ao paciente e não à lesão individual), a base integrada utiliza a **chave composta `(base, unidade_id)`** para mapear corretamente cada unidade dentro de sua fonte de origem.

### 3. Demonstração Quantitativa do Impacto da Escolha do Denominador
A escolha entre analisar dados **por imagem** versus **por unidade acadêmica/lesão** altera diretamente a proporção de malignidade e as conclusões estatísticas:

* **Análise por Imagem (Denominador = 42.395):**
  * Registros positivos para malignidade: **21.161**
  * Proporção de Malignidade: **49,91%**
* **Análise por Unidade Acadêmica (Denominador = 24.314 com alvo conhecido):**
  * Unidades positivas para malignidade: **10.911** (com 9 unidades apresentando conflito de alvo)
  * Proporção de Malignidade: **44,88%**

**Conclusão:** Múltiplas fotos da mesma lesão inflam a proporção de câncer em **5,03 pontos percentuais**. Analisar por **unidade acadêmica/lesão `(base, unidade_id)`** é indispensável para evitar o peso desproporcional de lesões hiperfotografadas e prevenir o **vazamento de dados (*data leakage*)** durante o treinamento de modelos de IA.
