# Contrato multibase 1.0

A versão 1.0 consome a exportação acadêmica fixada no inventário e os grupos técnicos da entrega HAM auditada. Os arquivos locais estão em `data/multibase/entrega/`. Campos, ordem e tipos físicos constam dos [esquemas Arrow](../reports/multibase/esquemas.csv).

| Produto | Chave e grão | Uso |
|---|---|---|
| multibase_imagens.parquet | base + id_imagem, uma observação do catálogo | Perfil de aquisição, auditoria, múltiplas vistas. Preserva as 43 colunas originais. |
| multibase_lesoes.parquet | base + unidade_id, uma unidade acadêmica | Reproduzir as 24.323 unidades da planilha. Filtrar tipo_unidade antes de interpretar como lesão. |
| multibase_eda.parquet | Mesma chave, apenas lesao_documentada | Análise principal de fatores associados. Contém 19.874 unidades de cinco fontes. |
| multibase_bi.csv | base, tipo_unidade, diagnóstico, maligno e partição | Somar a coluna n. Um alvo nulo identifica conflito. |
| multibase_ml_metadata.parquet | base + unidade_id no conjunto conservador | Conjunto de fatores para estudos futuros com particao_ml e grupo_ml como controles. |
| multibase_manifest.json | Uma execução local | Originais, esquemas e hashes dos produtos. |
| caracteristicas_fora_catalogo.csv | base + unidade_id | Casos presentes apenas nos detalhes, sem partição do catálogo. |
| conflitos.csv | base + unidade_id + campo (level_2) | Número de valores conhecidos distintos por campo em conflito. |

**Consumo.** Escolher um único grão antes de agregar. Juntar detalhes apenas em base + unidade_id com verificação de cardinalidade. Modelos, escores, encaminhamento, diagnóstico detalhado e confirmação são resultados ou controles. Os identificadores, origem e partições servem para estratificar e auditar. O alvo é maligno. A tabela ML entrega fatores selecionados, sem imagens; a separação de dados deve usar base + grupo_ml e somente particao_ml preenchida. A cobertura dos vínculos técnicos conhecidos é maior na HAM. A equipe ainda precisa definir a pergunta, as fontes compatíveis e o protocolo antes de treinar.

Os produtos do contrato HAM 1.1 e os modelos de sete classes têm caminhos próprios. Integrações multibase devem usar este contrato versionado. O pacote e as tabelas individuais ficam no ambiente autorizado. O repositório contém os agregados para revisão.
