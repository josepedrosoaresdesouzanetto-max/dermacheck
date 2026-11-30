"""Estratos de seis fontes. O denominador e a unidade acompanham cada tabela."""

import argparse
import tempfile
from pathlib import Path

import pandas as pd

from dermacheck.multibase import FACTORS, HABITS, counts, write_csv


def tables(run, out):
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp) / "estratos"
        stage.mkdir()
        _write_tables(run, stage)
        stage.rename(out)


def _write_tables(run, out):
    d = pd.read_parquet(run / "multibase_imagens.parquet")
    u = pd.read_parquet(run / "multibase_lesoes.parquet")
    rows = []
    for col in [*FACTORS, "diagnostico"]:
        for unit, frame in [("imagem", d), ("unidade_academica", u)]:
            grouped = counts(frame, ["base", "tipo_unidade", col]).rename(columns={col: "valor"})
            rows.append(grouped.assign(unidade=unit, campo=col))
    write_csv(pd.concat(rows), out / "fatores_seis_fontes.csv")
    rows = []
    for cut, frame in [("todas", u), ("biopsia", u[u.confirmado_biopsia.eq(True)])]:
        for source in [*sorted(u.base.unique()), "TOTAL"]:
            sub = frame if source == "TOTAL" else frame[frame.base.eq(source)]
            rows.append(
                [cut, source, len(sub), sub.maligno.notna().sum(), sub.maligno.eq(True).sum()]
            )
    write_csv(
        pd.DataFrame(rows, columns=["recorte", "base", "unidades", "alvos_conhecidos", "malignas"]),
        out / "b17_seis_fontes.csv",
    )
    pad = u.query("base=='pad_ufes20'").copy()
    pad["questionario_habitos"] = pad[HABITS].notna().sum(axis=1)
    rows = []
    for col in [
        *HABITS,
        *[c for c in pad if c.startswith("lesao_")],
        "diametro_maior_mm",
        "fototipo",
    ]:
        for n, sub in pad.groupby("questionario_habitos"):
            rows.append([col, n, len(sub), sub[col].count(), sub[col].isna().sum()])
    write_csv(
        pd.DataFrame(
            rows, columns=["campo", "respostas_habitos", "lesoes", "preenchido", "ausente"]
        ),
        out / "b14_cobertura.csv",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    tables(args.run, args.out)
