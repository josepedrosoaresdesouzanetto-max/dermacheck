"""Audita um produto publicado usando contagens SQL, originais e uma segunda execução."""

import argparse
import json
import sqlite3
from pathlib import Path

import pandas as pd

from dermacheck.multibase import FACTORS, GROUP, KEY, require, unique
from dermacheck.source import digest, json_out

PRODUCTS = {
    "ausencias.csv",
    "caracteristicas_fora_catalogo.csv",
    "classes.csv",
    "comparacao_origens.csv",
    "conflitos.csv",
    "fatores.csv",
    "idade.csv",
    "localizacao.csv",
    "multibase_bi.csv",
    "multibase_eda.parquet",
    "multibase_imagens.parquet",
    "multibase_lesoes.parquet",
    "multibase_ml_metadata.parquet",
    "particao_auditada.json",
    "particoes_ham.csv",
    "perfil.csv",
    "questionario_pad.csv",
    "reconciliacao.json",
    "sexo.csv",
}


def review(run, replica):
    manifests = [
        json.loads((path / "multibase_manifest.json").read_text(encoding="utf8"))
        for path in (run, replica)
    ]
    require(manifests[0]["produtos"] == manifests[1]["produtos"], "Produtos divergentes na réplica")
    require(manifests[0]["originais"] == manifests[1]["originais"], "Originais divergentes")
    for folder, manifest in zip((run, replica), manifests, strict=True):
        require(
            set(manifest["produtos"]) == PRODUCTS
            and {p.name for p in folder.iterdir()} == PRODUCTS | {"multibase_manifest.json"},
            "Inventário de saída incompleto ou inesperado",
        )
        for name, sha in manifest["produtos"].items():
            require(digest(folder / name) == sha, "Produto alterado " + name)
    source = Path(manifests[0]["raiz"]) / "02_dados"
    raw = pd.read_csv(source / "00_base_unica.csv", low_memory=False)
    images = pd.read_parquet(run / "multibase_imagens.parquet")
    pd.testing.assert_frame_equal(
        raw.convert_dtypes(), images[raw.columns].convert_dtypes(), check_dtype=False
    )
    units = pd.read_parquet(run / "multibase_lesoes.parquet")
    unique(images, KEY)
    unique(units, GROUP)
    with sqlite3.connect(":memory:") as sql:
        sql.create_function("lesao_pad", 1, lambda x: x.rsplit("_", 1)[0])
        raw.to_sql("origem", sql, index=False)
        rec = pd.read_sql_query(
            """select base,case when base='pad_ufes20' then lesao_pad(id_imagem)
          else id_grupo end unidade_id,count(*) n_imagens,
          case when count(distinct diagnostico)=1 then min(diagnostico) end diagnostico,
          case when count(distinct maligno)=1 then min(maligno) end maligno
          from origem group by 1,2 order by 1,2""",
            sql,
        )
        actual = units[rec.columns].sort_values(GROUP).reset_index(drop=True)
        actual["maligno"] = pd.to_numeric(actual.maligno)
        pd.testing.assert_frame_equal(
            rec.convert_dtypes(), actual.convert_dtypes(), check_dtype=False
        )
    derm = pd.read_csv(source / "originais/Derm7pt_meta.csv")
    assigned = {}
    for key, label in [("test", "teste"), ("valid", "validacao"), ("train", "treino")]:
        indices = pd.read_csv(source / f"originais/Derm7pt_{key}_indexes.csv").indexes
        require(not set(indices) & set(assigned), "Dois folds oficiais para o mesmo caso")
        assigned.update(dict.fromkeys(indices, label))
    require(set(assigned) == set(derm.index), "Cobertura dos folds oficiais")
    official = pd.Series(assigned).reindex(derm.index)
    official.index = "D7_" + derm.case_num.astype(str)
    sub = units.query("base=='derm7pt'").set_index("unidade_id")
    require(
        sub.particao_oficial_derm7pt.tolist() == official.loc[sub.index].tolist(),
        "Divisão Derm7pt incorreta",
    )
    return {
        "arquivos_originais": len(manifests[0]["originais"]),
        "bytes_originais": sum(x["bytes"] for x in manifests[0]["originais"].values()),
        "produtos_identicos": len(manifests[0]["produtos"]),
        "linhas_imagem": len(images),
        "colunas_originais_preservadas": len(raw.columns),
        "unidades_recontadas_sql": len(rec),
        "derm7pt_particao_diferente": int(sub.particao.ne(sub.particao_oficial_derm7pt).sum()),
        "imagens_id_repetido_entre_fontes": int(images.id_imagem.duplicated().sum()),
        "linhas_inteiramente_repetidas": int(raw.duplicated().sum()),
        "cobertura": images.groupby("base")[FACTORS + ["confirmado_biopsia"]]
        .count()
        .to_dict("index"),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("run", "replica", "out"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    require(not args.out.exists(), "Destino deve ser novo")
    json_out(args.out, review(args.run, args.replica))


if __name__ == "__main__":
    main()
