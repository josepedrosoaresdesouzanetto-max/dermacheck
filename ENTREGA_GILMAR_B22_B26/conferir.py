"""Conferência dos resultados sem importar o gerador. Mesmo conjunto de argumentos."""
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from scipy.special import expit
from scipy.stats import binomtest, rankdata

dados, multi, b15, dest = map(Path, sys.argv[1:])
public = dest/"Grupo"
checks = []
if not __debug__:
    raise ValueError("Execute sem a opção -O")


def read(name):
    return pd.read_csv(public/(name+".csv"), sep=";",decimal=",",encoding="utf-8-sig")


def ok(label):
    checks.append("OK | "+label)


def auc(y, score):
    y = np.asarray(y,dtype=bool)
    n = y.sum()
    return (rankdata(score)[y].sum()-n*(n+1)/2)/(n*(len(y)-n))


def close(a,b, tol=1e-8):
    np.testing.assert_allclose(a,b,atol=tol,rtol=0,equal_nan=True)


hashes = json.loads((public/"fontes.json").read_text(encoding="utf8"))
for name,digest in hashes.items():
    path = b15 if name==b15.name else (multi if name.endswith("parquet") else dados)/name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
ok("Hashes dos sete insumos de cálculo")
keys = ["base","unidade_id"]
les = pd.read_parquet(b15).set_index(keys).sort_index()
ml = pd.read_parquet(multi/"multibase_ml_metadata.parquet").set_index(keys).sort_index()
all_units = pd.read_parquet(multi/"multibase_lesoes.parquet").set_index(keys)
assert len(all_units)==24323 and len(les)==19874 and les.index.is_unique
assert les.index.equals(ml.index) and all_units.loc[les.index].tipo_unidade.eq("lesao_documentada").all()
ok("Grão e chaves de B15 e 1.1")
assert ml.particao_ml.isna().sum()==12
assert ml.dropna(subset=["particao_ml"]).reset_index().groupby(["base","grupo_ml"]).particao.nunique().max()==1
ok("Quarentena e separação dos grupos liberados por fonte")
raw = pd.read_csv(dados/"00_base_unica.csv",low_memory=False)
raw["unidade_id"]=np.where(raw.base=="pad_ufes20",raw.id_imagem.str.rsplit("_",n=1).str[0],raw.id_grupo)
catalog = raw.drop_duplicates(keys).set_index(keys).loc[les.index]
assert len(raw)==42395 and raw.groupby(keys).ngroups==24323
assert catalog.diagnostico.eq(all_units.loc[les.index].diagnostico).all()
assert catalog.maligno.eq(les.maligno).all()
ok("Rótulos documentados contra 42.395 linhas do catálogo")
complete = ml.dropna(subset=["idade_valida","sexo_pad","regiao_corpo","particao_ml"]).reset_index()
train = complete.particao.eq("treino")
test = complete.particao.eq("teste")
assert (train.sum(),test.sum())==(12453,2630) and not (train & test).any()
ok("B22 | treino estrito, validação fora do ajuste, teste exclusivo")
ratios = read("B22_OR")
results = read("B22_AUC")
for method, block in ratios.groupby("modelo"):
    cols = [np.ones(len(complete))]
    for term in block.termo:
        if term=="idade_10anos":
            cols.append(complete.idade_valida.to_numpy(dtype=float)/10)
        else:
            field=next(f for f in ["sexo_pad","regiao_corpo","base"] if term.startswith(f+"_"))
            cols.append(complete[field].eq(term[len(field)+1:]).to_numpy(dtype=float))
    x = np.column_stack(cols)
    y = complete.maligno.to_numpy(dtype=float)
    z = x[train]
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0]+[1e-6]*(len(beta)-1))
    for iteration in range(60):
        p=expit(z@beta)
        step=np.linalg.solve(z.T@((p*(1-p))[:,None]*z)+penalty,z.T@(y[train]-p)-penalty@beta)
        beta+=step
        if max(abs(step))<1e-10:
            break
    assert iteration<59
    close(beta[1:],block.beta,2e-4)
    close(np.log(block.OR),beta[1:],2e-4)
    close(auc(y[test],x[test]@beta),results.loc[results.modelo==method,"auc"].iloc[0],2e-5)
    ok("B22 | Newton independente e AUC por postos • "+method)
pred = pd.read_csv(dados/"02_predicoes_teste.csv")
prod=pred[pred.modelo=="producao"].copy()
prod["unidade_id"]=prod.id_grupo
pad=prod.base=="pad_ufes20"
prod.loc[pad,"unidade_id"]=prod.loc[pad,"id_imagem"].map(lambda s:s[:s.rindex("_")])
joined=complete[test].set_index(keys).join(prod.groupby(keys).score_malignidade.mean())
assert joined.score_malignidade.notna().all()
close(auc(joined.maligno,joined.score_malignidade),results[results.modelo=="imagem"].auc.iloc[0])
ok("B22 | 2.630 escores pareados por lesão e AUC por postos")
les["diagnostico"]=catalog.diagnostico
les["recorte"]=les.diagnostico.map({"mel":"mel_nv","nv":"mel_nv","bcc":"car_bkl","scc":"car_bkl",
                                    "akiec":"car_bkl","bkl":"car_bkl"})
db=sqlite3.connect(":memory:")
les.reset_index().to_sql("lesoes",db,index=False)
for row in read("B23_classes").itertuples():
    n=db.execute("select count(*) from lesoes where diagnostico=? and (?='geral' or base=?)",
                 (row.classe,row.base,row.base)).fetchone()[0]
    assert n==row.n
ok("B23 | classes e fontes por SQL")
for row in read("B23_clinicos").itertuples():
    assert row.fator in ("faixa_etaria","sexo_pad","regiao_corpo")
    def cnt(level, row=row):
        return db.execute(f"""select count(*),sum(maligno) from lesoes where recorte=?
            and (?='geral' or base=?) and coalesce({row.fator},'ausente')=?""",
            (row.recorte,row.base,row.base,level)).fetchone()
    n,k=cnt(row.nivel)
    m,l=cnt(row.referencia)
    assert (n,k,m)==(row.n,row.positivos,row.n_ref)
    close(100*k/n,row.pct_positivo)
    close(100*(k/n-l/m) if m else np.nan,row.dif_pp)
ok("B23 | todas as taxas clínicas e diferenças por SQL")
for row in read("B23_PAD").itertuples():
    assert row.fator in les.columns and row.fator.isidentifier()
    a,b,c,d,e=db.execute(f"""select sum({row.fator}=1),sum({row.fator}=0),
        sum({row.fator}*maligno),sum((1-{row.fator})*maligno),sum({row.fator} is null)
        from lesoes where base='pad_ufes20' and (recorte=? or ?='geral')""",
        (row.recorte,row.recorte)).fetchone()
    assert (a,b,c,d,e)==(row.n_sim,row.n_nao,row.pos_sim,row.pos_nao,row.ausentes)
    close([100*c/a,100*d/b,100*(c/a-d/b)],[row.pct_sim,row.pct_nao,row.dif_pp])
ok("B23 | 13 fatores PAD em três recortes por SQL")
growth=read("B23_crescimento")
for row in growth.itertuples():
    values=catalog[(catalog.index.get_level_values(0)=="pad_ufes20") & catalog.diagnostico.eq(row.classe)].lesao_cresceu
    assert (len(values),values.count(),values.sum())==(row.total,row.respondidas,row.cresceram)
    close(100*values.mean(),row.pct_cresceu)
ok("B23 | crescimento nos seis diagnósticos PAD contra a fonte")
cont=read("B23_contrastes")
assert len(cont)==23
close(cont.car_bkl_pp.abs()-cont.mel_nv_pp.abs(),cont.mudanca_magnitude_pp)
assert cont.direcao.eq("inverte").eq(cont.car_bkl_pp*cont.mel_nv_pp<0).all()
ok("B23 | mudanças de magnitude e direção")
db.execute("drop table lesoes")
pred.to_sql("pred",db,index=False)
matrix=read("B24_matrizes")
for r in matrix.itertuples():
    data=db.execute("""select maligno,score_malignidade>=limiar,score_malignidade,diagnostico='mel'
        from pred where modelo=? and (base=? and modalidade=? or ?='total')""",
        (r.modelo,r.base,r.modalidade,r.base)).fetchall()
    y,z,score,mel=np.asarray(data).T
    vp,fn,vn,fp=y@z,y@(1-z),(1-y)@(1-z),(1-y)@z
    close([vp,fn,vn,fp,vp/y.sum(),vn/(len(y)-y.sum()),z.mean(),mel.sum(),mel@z,auc(y,score)],
          [r.VP,r.FN,r.VN,r.FP,r.sens,r.esp,r.encaminhamento,r.mel_total,r.mel_enc,r.auc])
ok("B24 | 15 matrizes, limiares, taxas, melanomas e AUC por SQL e postos")
miss=pd.read_csv(dest/"Restrito/B24_melanomas_restrito.csv",sep=";",decimal=",")
wanted=prod[(prod.diagnostico=="mel") & (prod.score_malignidade<prod.limiar)]
assert len(miss)==len(wanted)==170 and list(miss.linha_csv)==list(wanted.index+2)
assert list(miss.id_imagem)==list(wanted.id_imagem)
ok("B24 | lista restrita de 170 referências de imagem")
wb=openpyxl.load_workbook(dados.parent/"05_planilhas_formatadas/02_desempenho_do_modelo.xlsx",
                          read_only=True,data_only=True)
xlsx=list(wb["Predições"].iter_rows(min_row=2,values_only=True))
assert len(xlsx)==len(pred)
for r,record in zip(xlsx,pred.itertuples(), strict=False):
    assert r[3]==record.id_imagem and (r[0]=="Produção")==(record.modelo=="producao")
    assert (r[9]=="Sim")==record.encaminhar_dermatologista and (r[5]=="Sim")==record.maligno
close([[r[7],r[8]] for r in xlsx],pred[["score_malignidade","limiar"]])
ok("B24 | 12.419 linhas contra a aba Predições")
for r in wb["Resumo da triagem"].iter_rows(min_row=5,values_only=True):
    name={"HAM10000":"ham10000","PAD-UFES-20":"pad_ufes20","ISIC 2019":"isic2019",
          "Derm7pt":"derm7pt","MILK10k":"milk10k","Fitzpatrick17k":"fitzpatrick17k"}[r[1]]
    model="producao" if r[0]=="Produção" else "candidato_v8"
    mode="dermatoscopia" if r[2]=="Dermatoscopia" else "clinica"
    m=matrix[(matrix.modelo==model)&(matrix.base==name)&(matrix.modalidade==mode)].iloc[0]
    close([m.n,m.VP+m.FN,m.sens,m.esp,m.FN,m.FP,m.encaminhamento],r[3:10])
ok("B24 | 13 resumos em cache da planilha")
for r,f in zip(wb["Cor da pele"].iter_rows(min_row=2,values_only=True),read("B25_fototipos").itertuples(),strict=True):
    assert r[2]==f.grupo_fototipo
    close(r[3:8],[f.n,f.n_malignos,f.sensibilidade,f.especificidade,f.taxa_encaminhamento])
    for prefix in ("sens","esp"):
        ci=binomtest(getattr(f,prefix+"_num"),getattr(f,prefix+"_den")).proportion_ci(method="wilson")
        close(ci,[getattr(f,prefix+"_inf"),getattr(f,prefix+"_sup")])
ok("B25 | oito agregados do XLSX e 16 intervalos de Wilson")
for r in read("B25_alarmes").itertuples():
    n,k=db.execute("""select count(*),sum(score_malignidade>=limiar) from pred where
       modelo='producao' and maligno=0 and diagnostico=? and (base=? or ?='geral')""",
       (r.classe,r.base,r.base)).fetchone()
    assert (n,k)==(r.benignas,r.FP)
    close(k/n,r.fracao_FP)
ok("B25 | contagens e taxas de alarmes por classe e fonte")
hist=list(wb["Histórico de treino"].iter_rows(min_row=2,values_only=True))
source=pd.read_csv(dados/"03_historico_treino.csv")
assert len(hist)==len(source)==121
for r,q in zip(hist,source.itertuples(), strict=False):
    assert (r[0],r[1])==(q.modelo,q.epoca)
    close(r[2:4],[q.loss_treino,q.valid_malignant_auc])
for r in read("B26_picos").itertuples():
    net=[v for v in hist if v[0]==r.rede]
    assert max(net,key=lambda a:a[3])[1]==r.pico and len(net)==r.epocas
ok("B26 | 121 épocas e picos de 13 redes contra o XLSX")
vers=read("B26_versoes")
for r in wb["Métricas por versão"].iter_rows(min_row=2,values_only=True):
    if r[3]=="geral":
        v=vers[vers.versao==r[0]].iloc[0]
        close([v.n,v.auc_maligno,v.balanced_accuracy,v.recall_melanoma,v.ece],[r[4],*r[9:13]])
ok("B26 | métricas das versões gerais contra o XLSX")
for r in read("B26_pareado").itertuples():
    for model,col in (("producao","producao"),("candidato_v8","v8")):
        sub=pred[pred.modelo.eq(model)&pred.base.isin(prod.base.unique())]
        if r.base!="total":
            sub=sub[sub.base.eq(r.base)&sub.modalidade.eq(r.modalidade)]
        y=sub.maligno.astype(int)
        z=sub.encaminhar_dermatologista.astype(int)
        mel=sub.diagnostico.eq("mel")
        met={"n": len(sub),"VP": sum(y*z),"FN": sum(y*(1-z)),"VN": sum((1-y)*(1-z)),"FP": sum((1-y)*z),
                 "sens": z[y==1].mean(),"esp": 1-z[y==0].mean(),"encaminhamento": z.mean(),
                 "mel_total": mel.sum(),"mel_enc": z[mel].sum(),"auc": auc(y,sub.score_malignidade)}
        close(met[r.indicador],getattr(r,col))
    close(r.v8-r.producao,r.delta)
ok("B26 | métricas nas 5.631 imagens comuns")
wb.close()
db.close()
(public/"Testes.txt").write_text("\n".join(checks)+"\n", encoding="utf8")
print(len(checks),"verificações concluídas")

