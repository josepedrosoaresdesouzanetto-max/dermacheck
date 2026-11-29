# Contrato de dados • versão 1.1

A versão 1.1 abaixo rege os produtos HAM10000 consumidos pelo ML histórico. A distribuição acadêmica com seis fontes tem grãos, alvos, partições e diretórios próprios. [Contrato multibase 1.0](contrato_multibase.md)

**Migração do agrupamento.** O formato e as colunas permanecem compatíveis com a versão 1. Para trabalho novo de modelagem, regenere os produtos e use o novo `split_group` do Parquet. Ele reúne as lesões de origem, os pares locais estritos e os 20 pares entre IDs distintos documentados por revisão externa. Desses, dois têm identidade inconclusiva e ficam juntos por precaução. A mudança de valor em 27 linhas pode invalidar divisões anteriores. Passe o mapeamento antigo a `check_partition(ml_atual, atribuicoes_antigas)` e, se houver sobreposição, refaça a divisão por grupo. Toda contagem de lesões continua baseada em `lesion_id`. [Evidência e reprodução](auditoria_complementar_final.md)

**Uma linha corresponde a um `image_id`.** A chave de lesão pode repetir. Todos os produtos ficam em `data/processed/`, ordenados por `image_id`. IDs são texto. Chaves e alvo são obrigatórios. O dicionário enumera os domínios, os tipos e os nulos. Uma alteração incompatível exige nova versão do contrato e revisão pelos módulos consumidores.

| Produto | Formato | Colunas em ordem |
|---|---|---|
| `lesoes_eda.parquet` | Parquet | lesion_id, image_id, dx, dx_type, age, sex, localization, dataset, archive, member, split_group, missing_fields |
| `lesoes_bi.csv` | CSV UTF-8 com BOM, vírgula, cabeçalho, nulo vazio | lesion_id, image_id, dx, dx_type, age, sex, localization, dataset, missing_fields |
| `lesoes_ml_metadata.parquet` | Parquet | image_id, lesion_id, split_group, archive, member, dx, age, sex, localization |

```python
from pathlib import Path
import pandas as pd
from dermacheck.metadata import FEATURES

base = Path("data/processed")
eda = pd.read_parquet(base / "lesoes_eda.parquet")
bi = pd.read_csv(
    base / "lesoes_bi.csv",
    encoding="utf-8-sig",
    dtype={"age": "Int64", "image_id": "string", "lesion_id": "string"},
)
ml = pd.read_parquet(base / "lesoes_ml_metadata.parquet")
X, y, groups = ml[FEATURES], ml["dx"], ml["split_group"]
print(len(bi), bi.lesion_id.nunique())
```

**BI e EDA.** No Power BI, importe com delimitador vírgula e tipo inteiro anulável para idade. Use contagem de linhas para imagens e contagem distinta de `lesion_id` para lesões. Recalcule a contagem distinta no contexto do filtro. Uma lesão pode estar em mais de uma coleção ou localização, de modo que a soma de subtotais pode superar o total distinto. Em uma proporção, identifique unidade e denominador e declare se excluiu ausências.

**Modelagem futura.** A única lista autorizada nesta interface para candidatos tabulares é `age, sex, localization`. O alvo é `dx`. IDs, caminhos, coleção de origem, método de confirmação e contagens de qualidade não entram em X. `archive` e `member` permitem recuperar os pixels para um estudo separado. Em avaliações por subgrupo, vincule esses metadados por chave depois da predição. Confirmação por seguimento está associada ao protocolo de referência e pode revelar a classe.

Antes de qualquer ajuste, atribua grupos inteiros a treino, validação e teste usando `split_group` como unidade. Esta chave mantém cada lesão junta e une eventuais pares muito próximos entre lesões. Examine o equilíbrio de classes por grupo. Ajuste imputação, codificação, reamostragem e seleção de atributos somente nos folds de treino. Exija um mapeamento de cada imagem a uma única partição. Para verificar um mapeamento criado pelo Módulo 3, use:

```python
from dermacheck.metadata import check_partition

check_partition(ml, atribuicoes)  # DataFrame com image_id e partition: train, validation ou test
```

Não há identificador de paciente. Se houver uma vinculação autorizada e confiável no futuro, use componentes que mantenham pacientes e grupos juntos. A heurística de imagens similares pode omitir duplicações transformadas. Nenhuma partição oficial de avaliação foi criada nesta entrega.

**Acesso a uma imagem local.**

```python
import zipfile
from PIL import Image

row = eda.iloc[0]
with zipfile.ZipFile(Path("data/raw") / row.archive) as archive:
    with archive.open(row.member) as stream, Image.open(stream) as image:
        print(image.format, image.size)
```

As origens e rótulos técnicos permanecem rastreáveis no CSV. Valores textuais desconhecidos são nulos analíticos e as idades publicadas são representadas em anos inteiros anuláveis. [Dicionário](dicionario_dados.md) · [Reprodução](guia_reproducao.md) · [Licença](fontes_e_licencas.md)
