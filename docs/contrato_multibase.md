# Contrato multibase 1.1

A versão 1.1 consome a exportação acadêmica fixada no inventário e os grupos técnicos da entrega HAM auditada. Os arquivos locais estão em `data/multibase/entrega-1.1/`. Campos, ordem e tipos físicos constam dos [esquemas Arrow](../reports/multibase/esquemas.csv).

| Produto | Chave e grão | Uso |
|---|---|---|
| multibase_imagens.parquet | base + id_imagem, uma observação do catálogo | Perfil de aquisição, auditoria, múltiplas vistas. Preserva as 43 colunas originais. |
| multibase_lesoes.parquet | base + unidade_id, uma unidade acadêmica | Reproduzir as 24.323 unidades da planilha. Filtrar tipo_unidade antes de interpretar como lesão. |
| multibase_eda.parquet | Mesma chave, apenas lesao_documentada | Análise principal de fatores associados. Contém 19.874 unidades de cinco fontes. |
| multibase_bi.csv | base, tipo_unidade, diagnóstico, maligno e partição | Somar a coluna n. Um alvo nulo identifica conflito. |
| multibase_ml_metadata.parquet | base + unidade_id no conjunto conservador | Conjunto de fatores para estudos futuros com particao_ml e grupo_ml como controles. |
| multibase_manifest.json | Uma execução local | Inventário de originais, cabeçalhos dos CSVs de entrada e hashes das saídas. Os tipos físicos estão no anexo Arrow. |
| caracteristicas_fora_catalogo.csv | base + unidade_id | Casos presentes apenas nos detalhes, sem partição do catálogo. |
| conflitos.csv | base + unidade_id + campo (level_2) | Número de valores conhecidos distintos por campo em conflito. |

**Consumo.** Escolher um único grão antes de agregar. Juntar detalhes apenas em base + unidade_id com verificação de cardinalidade. Modelos, escores, encaminhamento, diagnóstico detalhado e confirmação são resultados ou controles. Os identificadores, origem e partições servem para estratificar e auditar. O alvo é maligno. A tabela ML entrega fatores selecionados, sem imagens; a separação de dados deve usar base + grupo_ml e somente particao_ml preenchida. A cobertura dos vínculos técnicos conhecidos é maior na HAM. A equipe ainda precisa definir a pergunta, as fontes compatíveis e o protocolo antes de treinar.

Os produtos do contrato HAM 1.1 e os modelos de sete classes têm caminhos próprios. Integrações multibase devem usar este contrato versionado. O pacote e as tabelas individuais ficam no ambiente autorizado. O repositório contém os agregados para revisão.

## Regra de consumo das partições

No contrato entregue, filtre particao_ml preenchida e mantenha todas as linhas com a mesma chave (base, grupo_ml) na mesma partição e na mesma dobra de validação cruzada. Usar particao para preencher um nulo de particao_ml reintroduz um cruzamento conhecido. O campo original permanece disponível para reproduzir as planilhas. A auditoria encontrou seis componentes em conflito, abrangendo 12 unidades e 13 imagens.

Para reaproveitar essas unidades em um futuro experimento, crie uma versão nova do manifesto de partições. Antes de separar treino, validação e teste, una transitivamente os vínculos conhecidos de lesão, paciente e imagens relacionadas, inclusive vínculos entre fontes quando demonstrados. Sorteie componentes inteiros, verifique a interseção de grupos entre todas as partições e congele o manifesto antes de ajustar o modelo. A independência de paciente entre fontes e os vínculos visuais desconhecidos continuam limitantes. Essa alternativa está documentada para um treinamento futuro. O artefato atual aplica a quarentena. [Auditoria](../reports/multibase/aceite_independente.json)

A 1.1 conserva as chaves e os tipos da 1.0. Em lesões e EDA, o nome diagnóstico vem do catálogo quando o código consolidado é inequívoco. O leitor valida a concordância dos nomes já presentes na tabela de detalhes. Para importações, a fonte central é `02_dados/00_base_unica.csv`. O XLSX homônimo tem divergências numéricas documentadas. [Comparação e hashes](../reports/multibase/homologacao_reproducao.json)
