"""DermaCheck • Gilmar Júnior. Executar com Python 3.13 e os insumos autorizados."""
import argparse
import hashlib
import json
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

parser = argparse.ArgumentParser()
for arg in ("dados", "multi", "b15", "saida"):
    parser.add_argument(arg, type=Path)
args = parser.parse_args()
out = args.saida / "Grupo"
priv = args.saida / "Restrito"
out.mkdir(parents=True, exist_ok=True)
priv.mkdir(exist_ok=True)
warnings.simplefilter("error", ConvergenceWarning)
keys = ["base", "unidade_id"]
pair = ["base", "modalidade", "id_imagem"]
hashes = {}


def read(file, expected=None):
    digest = hashlib.sha256(file.read_bytes()).hexdigest()
    if expected and digest != expected:
        raise ValueError(f"Versão diferente do recibo: {file.name}")
    hashes[file.name] = digest
    if file.suffix == ".parquet":
        return pd.read_parquet(file)
    return pd.read_csv(file, low_memory=False)


def save(name, frame, directory=out):
    frame = frame.copy()
    if "treino" in frame:
        frame["treino"] = frame.treino.astype("Int64")
    frame.to_csv(directory / (name + ".csv"), sep=";", index=False, decimal=",",
                 float_format="%.9f", encoding="utf-8-sig")


def unit_id(frame):
    return frame.id_grupo.where(frame.base != "pad_ufes20",
                                frame.id_imagem.str.rsplit("_", n=1).str[0])


les = read(args.b15, "75baf74945e8756fa6d87ca6764aabc0518fcc3859d402f3ca4505d24675bf2f")
full = read(args.multi / "multibase_lesoes.parquet",
            "f058ed842f6c61ee5a11a7c4c4f29fa55f30da6b8b7e9a87cfeb90dfa755da10")
ml = read(args.multi / "multibase_ml_metadata.parquet",
          "cd7219e04e66f5805da72040a2dfbfc7fbd08613b3ab33b2e36b244062688874")
labels = full[full.tipo_unidade == "lesao_documentada"]
assert len(les) == len(labels) == len(ml) == 19874
for other in (labels, ml):
    fields = ["maligno", "particao", "sexo_pad", "idade_valida", "regiao_corpo", "faixa_etaria"]
    pd.testing.assert_frame_equal(les.set_index(keys)[fields].sort_index(),
                                  other.set_index(keys)[fields].sort_index(), check_dtype=False)
les = les.merge(labels[keys + ["diagnostico"]], on=keys, validate="1:1")
les = les.merge(ml[keys + ["grupo_ml", "particao_ml"]], on=keys, validate="1:1")
assert len(les) == 19874 and les.diagnostico.notna().all()
assert les.maligno.eq(les.diagnostico.isin(["mel", "bcc", "scc", "akiec"])).all()
allowed = les.dropna(subset=["particao_ml"])
assert len(allowed) == 19862 and allowed.particao_ml.eq(allowed.particao).all()
assert allowed.grupo_ml.notna().all()
assert allowed.groupby(["base", "grupo_ml"]).particao_ml.nunique().max() == 1
pred = read(args.dados / "02_predicoes_teste.csv")
prod = pred[pred.modelo == "producao"].copy()
prod["unidade_id"] = unit_id(prod)
prod["linha_csv"] = prod.index + 2
candidate = pred[pred.modelo == "candidato_v8"]
assert not pred.duplicated(["modelo"] + pair).any()
assert pred.score_malignidade.ge(pred.limiar).eq(pred.encaminhar_dermatologista).all()

# B22. As categorias de referência são fixadas antes de olhar o teste.
def models(sample, tag):
    clean = sample.dropna(subset=["idade_valida", "sexo_pad", "regiao_corpo"]).copy()
    train = clean[clean.particao_ml == "treino"]
    test = clean[clean.particao_ml == "teste"].copy()
    refs = {"sexo_pad": "feminino", "regiao_corpo": "tronco", "base": "ham10000"}
    def encode(x):
        z = pd.get_dummies(x[list(refs)], dtype=float)
        z["idade_10anos"] = x.idade_valida / 10
        return z
    design = encode(train)
    valid = encode(test)
    assert set(valid.columns) <= set(design.columns)
    design = design.drop(columns=[k + "_" + v for k,v in refs.items()])
    valid = valid.reindex(columns=design.columns, fill_value=0)
    bases = [x for x in design if x.startswith("base_")]
    clinical = [x for x in design if x not in bases]
    fits = {"idade": ["idade_10anos"], "somente_base": bases, "clinico": clinical,
            "com_base": list(design)}
    for name, cols in fits.items():
        model = LogisticRegression(C=1e6, max_iter=5000, tol=1e-10)
        model.fit(design[cols], train.maligno.astype(int))
        test[name] = model.predict_proba(valid[cols])[:, 1]
        for term, coef in zip(cols, model.coef_[0], strict=False):
            ratios.append([tag, name, term, float(coef), np.exp(coef)])
        scores.append([tag, name, len(train), len(test), int(test.maligno.sum()),
                       roc_auc_score(test.maligno, test[name])])
    return test


ratios, scores = [], []
test = models(allowed, "protegido")
image = prod.groupby(keys, as_index=False).agg(imagem=("score_malignidade", "mean"),
                                              alvo=("maligno", "first"))
matched = test.merge(image, on=keys, validate="1:1")
assert matched.maligno.eq(matched.alvo).all()
for name in ["clinico", "com_base", "imagem"]:
    scores.append(["pareado", name, None, len(matched), int(matched.maligno.sum()),
                   roc_auc_score(matched.maligno, matched[name])])
save("B22_AUC", pd.DataFrame(scores, columns=["amostra","modelo","treino","teste","positivos","auc"]))
save("B22_OR", pd.DataFrame(ratios, columns=["amostra","modelo","termo","beta","OR"]))
flow = les.assign(completo=les[["idade_valida","sexo_pad","regiao_corpo"]].notna().all(axis=1))
save("B22_fluxo", flow.groupby(["base", "particao", "completo"],as_index=False).agg(
    total=("maligno","size"), permitidas=("particao_ml","count")))

# B23. O denominador é o número de lesões com o fator observado em cada recorte.
subsets = {"mel_nv":["mel","nv"], "car_bkl":["bcc","scc","akiec","bkl"]}
factors = ["lesao_sangra","lesao_doi","lesao_coca","lesao_cresceu","lesao_mudou",
           "lesao_elevada","fuma","bebe_alcool","usa_agrotoxico","historico_cancer_pele",
           "historico_cancer","tem_agua_encanada","tem_rede_esgoto"]
clinical = {"faixa_etaria":"<30","sexo_pad":"feminino","regiao_corpo":"tronco"}
rows, changes, counts, padrows = [], {}, [], []


def pct(y):
    return 100 * y.mean() if len(y) else np.nan


def alert(a, b):
    if not len(a) or not len(b):
        return "sem comparação"
    return "poucos benignos" if min((~a).sum(), (~b).sum()) < 10 else "sem alerta de contagem"


for cut, codes in subsets.items():
    group = les[les.diagnostico.isin(codes)]
    for source, subset in [("geral", group), *group.groupby("base")]:
        for code in codes:
            counts.append([cut,source,code,int(subset.diagnostico.eq(code).sum())])
        for field, ref in clinical.items():
            values = subset[field].fillna("ausente")
            reference = subset.maligno[values == ref]
            for value in sorted(values.unique()):
                target = subset.maligno[values == value]
                delta = pct(target)-pct(reference)
                flag = alert(target,reference)
                rows.append([cut,source,field,value,len(target),int(target.sum()),pct(target),
                             ref,len(reference),delta,flag])
                if source=="geral" and value not in [ref,"ausente"]:
                    changes.setdefault((field,value,ref),{})[cut] = (delta,flag)
pad = les[les.base == "pad_ufes20"]
for cut, codes in {"geral":list(pad.diagnostico.unique()), **subsets}.items():
    part = pad[pad.diagnostico.isin(codes)]
    for factor in factors:
        yes = part.maligno[part[factor].eq(True).fillna(False)]
        no = part.maligno[part[factor].eq(False).fillna(False)]
        diff = pct(yes)-pct(no)
        flag = alert(yes,no)
        padrows.append([cut,factor,len(part),int(part[factor].isna().sum()),len(yes),int(yes.sum()),
                        pct(yes),len(no),int(no.sum()),pct(no),diff,flag])
        if cut != "geral":
            changes.setdefault((factor,"sim","não"),{})[cut] = (diff,flag)
save("B23_classes",pd.DataFrame(counts,columns=["recorte","base","classe","n"]))
save("B23_clinicos",pd.DataFrame(rows,columns=["recorte","base","fator","nivel","n","positivos",
     "pct_positivo","referencia","n_ref","dif_pp","alerta"]))
save("B23_PAD",pd.DataFrame(padrows,columns=["recorte","fator","n","ausentes","n_sim","pos_sim",
     "pct_sim","n_nao","pos_nao","pct_nao","dif_pp","alerta"]))
comparisons = []
for key, by_cut in changes.items():
    (a,fa),(b,fb) = [by_cut.get(c,(np.nan,"sem comparação")) for c in subsets]
    direction = "indefinida"
    if np.isfinite(a+b):
        direction = "inverte" if a*b<0 else ("nula em algum recorte" if a*b==0 else "mantém")
    comparisons.append([*key,a,b,direction,abs(b)-abs(a),fa,fb])
save("B23_contrastes",pd.DataFrame(comparisons,columns=["fator","nivel","referencia","mel_nv_pp",
     "car_bkl_pp","direcao","mudanca_magnitude_pp","alerta_mel","alerta_car"]))
growth = pad.groupby("diagnostico").lesao_cresceu.agg(["size","count","sum"]).reset_index()
growth.columns = ["classe","total","respondidas","cresceram"]
growth["cresceram"] = growth.cresceram.astype(int)
growth["pct_cresceu"] = 100*growth.cresceram/growth.respondidas
save("B23_crescimento",growth)

# B24 e B26. O limiar é o publicado em cada predição, sem otimização no teste.
def metrics(g):
    y, z = g.maligno, g.encaminhar_dermatologista
    tp, tn = int((y & z).sum()), int((~y & ~z).sum())
    fn, fp = int((y & ~z).sum()), int((~y & z).sum())
    mel = g.diagnostico.eq("mel")
    return {"n": len(g),"VP": tp,"FN": fn,"VN": tn,"FP": fp,"sens": tp/(tp+fn),"esp": tn/(tn+fp),
                "encaminhamento": z.mean(),"mel_total": int(mel.sum()),"mel_enc": int(z[mel].sum()),
                "auc": roc_auc_score(y,g.score_malignidade)}


matrix = []
for model, frame in pred.groupby("modelo"):
    for (source,mode), sub in frame.groupby(["base","modalidade"]):
        matrix.append(dict(modelo=model,base=source,modalidade=mode,limiar=sub.limiar.iloc[0],
                           **metrics(sub)))
    matrix.append(dict(modelo=model,base="total",modalidade="todas",**metrics(frame)))
save("B24_matrizes",pd.DataFrame(matrix))
missed = prod[(prod.diagnostico=="mel") & ~prod.encaminhar_dermatologista]
save("B24_melanomas_restrito",missed[["linha_csv",*pair,"score_malignidade","limiar"]],priv)
save("B24_erros_por_origem",missed.groupby(["base","modalidade"]).size().reset_index(name="n"))
common = candidate.merge(prod[pair+["maligno"]],on=pair,validate="1:1",suffixes=("","_prod"))
assert len(common) == len(prod) and common.maligno.eq(common.maligno_prod).all()
paired = []
for (source,mode), sub in [ (("total","todas"),common), *common.groupby(["base","modalidade"])]:
    other = prod if source=="total" else prod[(prod.base==source)&(prod.modalidade==mode)]
    before, after = metrics(other),metrics(sub)
    for name in before:
        paired.append([source,mode,name,before[name],after[name],after[name]-before[name]])
save("B26_pareado",pd.DataFrame(paired,columns=["base","modalidade","indicador","producao","v8","delta"]))

# B25. Os agregados de fototipo têm limiares próprios, distintos de 02.
audit = read(args.dados / "05_auditoria_fototipo.csv")
def wilson(k,n):
    z = 1.95996398454
    p = k/n
    middle = p+z*z/(2*n)
    half = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [(middle+s*half)/(1+z*z/n) for s in (-1,1)]


for name, den in [("sens",audit.n_malignos), ("esp",audit.n-audit.n_malignos)]:
    field = "sensibilidade" if name=="sens" else "especificidade"
    num = (audit[field]*den).round().astype(int)
    assert np.allclose(num/den,audit[field],atol=0.00005,rtol=0)
    audit[name+"_num"] = num
    audit[name+"_den"] = den
    audit[[name+"_inf",name+"_sup"]] = [wilson(k,n) for k,n in zip(num,den, strict=False)]
save("B25_fototipos",audit)
false = []
for src, subset in [("geral",prod), *prod.groupby("base")]:
    for code,g in subset[~subset.maligno].groupby("diagnostico"):
        false.append([src,code,len(g),int(g.encaminhar_dermatologista.sum()),g.encaminhar_dermatologista.mean()])
save("B25_alarmes",pd.DataFrame(false,columns=["base","classe","benignas","FP","fracao_FP"]))

# B26. Um painel por rede, com eixos separados por métrica.
versions = read(args.dados / "04_metricas_por_versao.csv")
save("B26_versoes",versions[versions.recorte=="geral"])
history = read(args.dados / "03_historico_treino.csv")
peaks = []
for page, netlist in enumerate([history.modelo.unique()[:7],history.modelo.unique()[7:]],1):
    fig, axes = plt.subplots(len(netlist),2,figsize=(9,1.52*len(netlist)+0.65),squeeze=False)
    for line,net in enumerate(netlist):
        part = history[history.modelo==net].sort_values("epoca")
        assert part.epoca.tolist() == list(range(1,len(part)+1))
        best = part.loc[part.valid_malignant_auc.idxmax()]
        last = part.iloc[-1]
        sign = ("pico final" if last.epoca==best.epoca else
                "sinal possível" if last.loss_treino<best.loss_treino else "inconclusivo")
        peaks.append([net,len(part),best.epoca,best.valid_malignant_auc,last.valid_malignant_auc,
                      best.loss_treino,last.loss_treino,sign])
        for col,(field,color) in enumerate([("loss_treino","#1a7185"),("valid_malignant_auc","#764b9e")]):
            ax = axes[line,col]
            ax.plot(part.epoca,part[field],color=color,marker=".",linewidth=1.6)
            ax.scatter(best.epoca,best[field],color="#d45a22",s=24,zorder=3)
            ax.set_xticks(part.epoca)
            ax.tick_params(labelsize=7,length=0)
            ax.grid(axis="y",alpha=0.22)
            ax.spines[:].set_visible(False)
            ax.set_title(net if col==0 else f"Pico de AUC {best.valid_malignant_auc:.4f} na época {best.epoca}",
                         fontsize=9,loc="left",color="#15364c")
            ax.ticklabel_format(axis="y",style="plain",useOffset=False)
    fig.suptitle("Perda de treino                    AUC de validação por época",fontsize=14,color="#15364c")
    fig.tight_layout(pad=1.15)
    fig.savefig(out/f"B26_curvas_{page}.png",dpi=155)
    plt.close(fig)
save("B26_picos",pd.DataFrame(peaks,columns=["rede","epocas","pico","auc_pico","auc_final",
                                            "loss_no_pico","loss_final","leitura"]))
(out/"fontes.json").write_text(json.dumps(hashes,indent=2),encoding="utf8")



