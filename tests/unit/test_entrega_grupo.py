"""Consistência dos produtos agregados, sem insumos clínicos no CI."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def ler(arquivo):
    with (ROOT / arquivo).open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream, delimiter=";"))


def numero(valor):
    return float(valor.replace(",", "."))


def test_ranking_b28_diferencas_e_n():
    ranking = ler("docs/ranking_B28.csv")
    referencia = {
        r["fator"]: r for r in ler("ENTREGA_GILMAR_B22_B26/B23_PAD.csv") if r["recorte"] == "geral"
    }
    assert len(ranking) == len({r["campo"] for r in ranking}) == 11
    assert sum(r["fonte"] == "PAD-UFES-20" for r in ranking) == 8
    anterior = 100
    for r in ranking:
        assert int(r["n_com"]) + int(r["n_sem"]) == int(r["n"])
        for lado in ("com", "sem"):
            taxa = int(r["pos_" + lado]) / int(r["n_" + lado])
            assert abs(taxa - numero(r[lado])) < 1e-8
        delta = numero(r["diferenca_pp"])
        assert abs(delta - 100 * (numero(r["com"]) - numero(r["sem"]))) < 1e-6
        assert abs(delta) <= anterior
        anterior = abs(delta)
        if r["fonte"] == "PAD-UFES-20":
            s = referencia[r["campo"]]
            assert [r[k] for k in ("n_com", "pos_com", "n_sem", "pos_sem")] == [
                s[k] for k in ("n_sim", "pos_sim", "n_nao", "pos_nao")
            ]


def test_painel_b29_denominadores():
    html = (ROOT / "docs/painel_dermacheck.html").read_text(encoding="utf-8")
    dados, _ = json.JSONDecoder().raw_decode(html.split("const D=", 1)[1])
    assert dados["biopsia"]["Todas"] == [[8751, 19874], [5873, 9074]]
    assert len(dados["biopsia"]) == 7
    assert dados["foto"][-1][1:] == [15, 43]
    assert sum(sum(r[2:]) for r in dados["triagem"]) == 5631
    for campo, n in [("idade", 18768), ("sexo", 19085), ("regiao", 19562)]:
        assert sum(v[1] for v in dados[campo]["Todas"].values()) == n
        for k, par in dados[campo]["Todas"].items():
            for i in (0, 1):
                assert sum(v[k][i] for b, v in dados[campo].items() if b != "Todas") == par[i]
