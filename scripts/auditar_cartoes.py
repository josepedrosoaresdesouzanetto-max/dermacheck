"""Reconta os anexos de B11, B12 e B17 usados na homologação."""

import argparse
import json
import sqlite3
import tempfile
from pathlib import Path

import pandas as pd


def audit(run, out):
    if out.exists():
        raise FileExistsError(out)
    source = Path(json.loads((run / "multibase_manifest.json").read_text(encoding="utf8"))["raiz"])
    folder = source / "02_dados"
    img = pd.read_csv(folder / "00_base_unica.csv", low_memory=False)
    details = pd.read_csv(folder / "06_base_caracteristicas_lesao.csv")
    units = pd.read_parquet(run / "multibase_lesoes.parquet")
    eda = pd.read_parquet(run / "multibase_eda.parquet")
    # O recorte analítico segue o grão conservador. O perfil inclui os proxies do curso.
    with sqlite3.connect(":memory:") as db:
        for table, frame in [("imagens", img), ("unidades", units), ("eda", eda)]:
            frame.to_sql(table, db, index=False)
        profile = pd.read_sql_query(
            """
            WITH i AS (SELECT base, COUNT(*) imagens, SUM(maligno) positivas_imagem
                       FROM imagens GROUP BY base)
            SELECT i.*, COUNT(*) unidades, AVG(n_imagens) media_imagens, MAX(n_imagens) max_imagens,
                   COUNT(maligno) alvos_conhecidos, SUM(maligno) positivas_unidade
            FROM unidades JOIN i USING (base) GROUP BY base ORDER BY base
        """,
            db,
        )
        factors = []
        for field in [
            "faixa_etaria",
            "sexo_pad",
            "regiao_corpo",
            "fototipo",
            "fuma",
            "bebe_alcool",
            "usa_agrotoxico",
            "historico_cancer_pele",
            "historico_cancer",
        ]:
            result = pd.read_sql_query(
                f"""
                WITH amostra AS (
                    SELECT base, {field} valor, maligno, 'todas' recorte FROM eda
                    UNION ALL SELECT base, {field}, maligno, 'biopsia'
                    FROM eda WHERE confirmado_biopsia=1
                ), recortes AS (
                    SELECT * FROM amostra UNION ALL SELECT 'TOTAL', valor, maligno, recorte FROM amostra
                )
                SELECT recorte, base, valor, COUNT(*) unidades, COUNT(maligno) alvos_conhecidos,
                       SUM(maligno) positivas, 100.0*AVG(maligno) percentual
                FROM recortes GROUP BY recorte, base, valor ORDER BY recorte, base, valor
            """,
                db,
            )
            factors.append(result.assign(fator=field))
    missing = pd.concat(
        [
            pd.DataFrame(
                {
                    "arquivo": name,
                    "campo": frame.columns,
                    "linhas": len(frame),
                    "nulos": frame.isna().sum().values,
                }
            )
            for name, frame in [
                ("00_base_unica.csv", img),
                ("06_base_caracteristicas_lesao.csv", details),
            ]
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp) / "anexos"
        stage.mkdir()
        for name, frame in [
            ("b11_graos", profile),
            ("b12_ausencias", missing),
            ("b17_fatores_eda", pd.concat(factors)),
        ]:
            frame.to_csv(stage / (name + ".csv"), index=False, lineterminator="\n")
        stage.rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    audit(args.run, args.out)
