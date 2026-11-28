# Dicionário de dados • HAM10000 v4.0

**Atualização de `split_group` no contrato 1.1.** Representa o menor ID de lesão de um componente ligado por lesão de origem, igualdade de pixels, similaridade local estrita ou par incluído nas duas listas verificadas da revisão externa. Os 7.450 grupos técnicos servem ao particionamento. A contagem por `lesion_id` publicado continua 7.470. Os sinais de auditoria ficam fora das três interfaces. Em `visual.csv`, `lap_var` mede detalhe, `mean_luma` mede luminância, `black_fraction` e `white_fraction` medem saturação nas caudas, `dark_corners` e `thin_dark` rastreiam possíveis bordas e estruturas escuras finas. `pixel_sha256` identifica dimensões e pixels RGB decodificados. Em `pair_evidence.csv`, `reference`, `published_similarity` e `group_link` documentam procedência, escore publicado e vínculo de partição. [Definições e limites](auditoria_complementar_final.md)

O CSV original contém oito campos em cada registro. Seus nomes permanecem nas interfaces que os utilizam. Para cada campo, a ausência abaixo é calculada após a normalização, sobre 10.015 imagens. A coluna `missing` da tabela de completude soma vazios e sentinelas aplicáveis. Um valor cuja grafia é `unknown` é identificável na fonte mesmo depois da conversão para nulo em uma saída. [Completude por campo](../reports/tables/completeness.csv)

| Original → saída | Tipo tratado / unidade | Definição, domínio e validação | Ausentes | Regra, uso e restrição |
|---|---|---|---:|---|
| lesion_id → lesion_id | texto | Chave publicada de lesão, padrão HAM_ + sete dígitos, obrigatória | 0 (0%) | Aparar bordas. Usar para agrupar e contar lesões distintas. Pode repetir e não identifica paciente. |
| image_id → image_id | texto | Chave publicada da imagem, ISIC_ + sete dígitos, única e obrigatória | 0 (0%) | Aparar bordas. Relaciona arquivo e linha. Excluir dos preditores. |
| dx → dx | texto categórico | Classe publicada, um dos sete códigos descritos abaixo | 0 (0%) | Conferir domínio e minúsculas. Alvo futuro e agrupador para descrição. Não representa nível de risco. |
| dx_type → dx_type | texto categórico | Método que sustentou o rótulo na fonte. histo, follow_up, consensus, confocal | 0 (0%) | Minúsculas, domínio fechado. Usar para auditoria e análise de vieses. Excluir dos preditores de triagem. |
| age → age | Int64 anulável / anos | Idade registrada na base. Valores observados de 0 a 85 em incrementos de cinco. Valores preenchidos devem ser numéricos, inteiros e não negativos | 57 (0,57%) | Vazio passa a nulo. Conversão exata das idades preenchidas. Usar a granularidade publicada. Zero foi preservado. |
| sex → sex | texto categórico | Sexo conforme registro da fonte. female, male, unknown (origem) | 57 (0,57%) | unknown passa a nulo. Candidato descritivo sujeito a ausência. O cadastro não documenta identidade de gênero. |
| localization → localization | texto categórico | Região anatômica. Domínio abaixo, incluindo unknown no original | 234 (2,34%) | unknown passa a nulo. Manter a granularidade original, inclusive trunk e suas localizações mais específicas. |
| dataset → dataset | texto categórico | Subcoleção de aquisição. rosendahl, vidir_modern, vienna_dias, vidir_molemax | 0 (0%) | Rastrear origem e avaliar viés de seleção. Excluir dos preditores. Um mesmo lesion_id pode ocorrer em duas subcoleções. |

**Classes de referência.** `akiec` agrupa queratoses actínicas e carcinoma intraepitelial, incluindo doença de Bowen. `bcc` corresponde a carcinoma basocelular. `bkl` reúne lesões queratósicas benignas, incluindo queratose seborreica, lentigo solar e queratose liquenoide. `df` é dermatofibroma, `mel` é melanoma, `nv` são nevos melanocíticos e `vasc` agrupa lesões vasculares. As definições vêm da taxonomia dos autores. [Publicação científica](https://doi.org/10.1038/sdata.2018.161)

**Métodos e locais.** `histo` indica histopatologia, `follow_up` seguimento, `consensus` consenso de especialistas e `confocal` microscopia confocal. As regiões textuais observadas são abdomen, acral, back, chest, ear, face, foot, genital, hand, lower extremity, neck, scalp, trunk e upper extremity. O sentinela unknown completa o domínio da fonte. Os nomes originais permitem reproduzir filtros sem depender de tradução.

| Campo novo | Tipo / unidade | Origem, valores e regra | Ausentes | Uso e restrição |
|---|---|---|---:|---|
| archive | texto | Nome de um dos dois ZIPs registrados no manifesto. Obtido do inventário | 0 (0%) | Localizar o contêiner relativo a data/raw. Excluir de X. |
| member | texto | Nome interno real, neste recorte image_id + .jpg. Validado contra a lista central do ZIP | 0 (0%) | Abrir diretamente com zipfile usando archive + member. Excluir de X. |
| split_group | texto | ID mínimo de lesão do componente ligado pelas regras de similaridade e pela lesão original | 0 (0%) | Atribuir o componente inteiro a uma partição. Chave técnica sem interpretação clínica. |
| missing_fields | int8 / campos | Soma de ausências nas oito variáveis tratadas. Limites lógicos de 0 a 8. Observados 0, 1 e 3 | 0 (0%) | Sinalizar completude e selecionar denominadores. Não usar como atributo preditor. |

As colunas auxiliares foram conferidas ao reconciliar os produtos com os originais e os membros dos arquivos. O CSV de BI representa nulos por campos vazios. [Contrato das três interfaces](contrato_dados.md) · [Distribuições completas](../reports/tables/distributions.csv)
