"""Conferência pós-exportação a partir do catálogo e das arestas HAM auditadas."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import pandas as pd

from dermacheck.multibase import GROUP, require, unique
from dermacheck.multibase_review import review
from dermacheck.source import digest, json_out


def component_labels(nodes, pairs):
    adjacency = defaultdict(set)
    for left, right in pairs:
        adjacency[left].add(right)
        adjacency[right].add(left)
    labels = {}
    for node in sorted(nodes):
        if node in labels:
            continue
        pending = [node]
        while pending:
            current = pending.pop()
            if current not in labels:
                labels[current] = node
                pending.extend(adjacency[current])
    return labels


def audit(run, replica, ham, published, individual):
    evidence = review(run, replica)
    manifest = json.loads((run / "multibase_manifest.json").read_text(encoding="utf8"))
    inventory = json.loads(published.read_text(encoding="utf8"))
    require(
        inventory["produtos"] == manifest["produtos"] and len(manifest["produtos"]) == 19,
        "Divergência com os produtos versionados",
    )
    root = Path(manifest["raiz"])
    for path, spec in inventory["originais"].items():
        require(digest(root / path) == spec["sha256"], "Original alterado: " + path)
    academic = pd.read_csv(root / "02_dados/01_catalogo_imagens.csv")
    original = academic.query("base=='ham10000'").set_index("id_imagem", verify_integrity=True)
    edge_path = ham / "reports/private/pair_evidence.csv"
    receipt = json.loads((ham / "data/manifests/delivery.json").read_text(encoding="utf8"))
    require(
        digest(edge_path) == receipt["outputs"]["reports/private/pair_evidence.csv"],
        "Fonte HAM alterada",
    )
    edges = pd.read_csv(edge_path).query("group_link").copy()
    unique(edges, ["left_id", "right_id"])
    for side in ("left", "right"):
        ids = edges[side + "_id"]
        require(ids.map(original.id_grupo).equals(edges["lesion_" + side]), "Lesão divergente")
        edges[side + "_partition"] = ids.map(original.particao)
    labels = component_labels(
        original.id_grupo.unique(),
        edges[["lesion_left", "lesion_right"]].itertuples(index=False, name=None),
    )
    units = pd.read_parquet(run / "multibase_lesoes.parquet").set_index(
        GROUP, verify_integrity=True
    )
    eda = pd.read_parquet(run / "multibase_eda.parquet").set_index(GROUP, verify_integrity=True)
    pd.testing.assert_frame_equal(
        units.query("tipo_unidade=='lesao_documentada'").convert_dtypes(), eda.convert_dtypes()
    )
    ml = pd.read_parquet(run / "multibase_ml_metadata.parquet").set_index(
        GROUP, verify_integrity=True
    )
    pd.testing.assert_frame_equal(
        ml[eda.columns.intersection(ml.columns)], eda[eda.columns.intersection(ml.columns)]
    )
    h = ml.loc["ham10000"].copy()
    h["component"] = h.index.map(labels)
    require(h.component.notna().all() and len(h) == original.id_grupo.nunique(), "Cobertura HAM")
    flags = h.groupby("component").particao.transform("nunique").gt(1)
    require(
        h.groupby("component").grupo_ml.nunique().eq(1).all()
        and h.groupby("grupo_ml").component.nunique().eq(1).all(),
        "Componentes divergentes",
    )
    pd.testing.assert_series_equal(
        h.particao.mask(flags).astype("string"), h.particao_ml.astype("string"), check_names=False
    )
    pairs = edges[["left_id", "right_id", "left_partition", "right_partition"]].copy()
    pairs["dividido"] = pairs.left_partition.ne(pairs.right_partition)
    pd.testing.assert_frame_equal(
        pairs.reset_index(drop=True), pd.read_csv(run / "particoes_ham.csv")
    )
    other = ml.drop(index="ham10000", level="base")
    pd.testing.assert_series_equal(other.particao, other.particao_ml, check_names=False)
    require(
        ml.reset_index().groupby(["base", "grupo_ml"]).particao_ml.nunique().le(1).all(),
        "Vazamento",
    )
    cross = edges.loc[pairs.dividido].copy()
    cross["grupo_ml"] = cross.lesion_left.map(h.grupo_ml)
    cross["unidades_componente"] = cross.grupo_ml.map(h.grupo_ml.value_counts())
    cross["imagens_componente"] = cross.grupo_ml.map(
        original.id_grupo.map(h.grupo_ml).value_counts()
    )
    require(cross.lesion_right.map(h.grupo_ml).eq(cross.grupo_ml).all(), "Par separado")
    require(cross.grupo_ml.nunique() == h.loc[flags, "grupo_ml"].nunique(), "Quarentena divergente")
    require(not individual.exists(), "Destino individual já existe")
    individual.parent.mkdir(parents=True, exist_ok=True)
    cross.to_csv(individual, index=False, lineterminator="\n")
    evidence.update(
        pares=len(edges),
        pares_divididos=len(cross),
        grupos_em_quarentena=cross.grupo_ml.nunique(),
        unidades_em_quarentena=int(flags.sum()),
        imagens_em_quarentena=int(original.id_grupo.isin(h.index[flags]).sum()),
        elegiveis_particao_ml=int(ml.particao_ml.notna().sum()),
        sha256_casos=digest(individual),
        unidades_por_tipo=units.tipo_unidade.value_counts().to_dict(),
    )
    return evidence


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "replica", "ham", "inventario", "individual", "resumo"):
        parser.add_argument(name, type=Path)
    a = parser.parse_args()
    require(not a.resumo.exists(), "Destino de resumo já existe")
    json_out(a.resumo, audit(a.run, a.replica, a.ham, a.inventario, a.individual))
