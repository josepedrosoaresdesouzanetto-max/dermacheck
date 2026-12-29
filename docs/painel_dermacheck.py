"""Painel DermaCheck (cartão B29). Uso: python painel_dermacheck.py Analises_B12_B14_tabelas_dinamicas.xlsx
Gera painel_dermacheck.html (abre no navegador, sem internet). Idade, sexo e região vêm da planilha agregada
(19.874 lesões documentadas); confirmação por biópsia (B17), triagem (B24) e fototipo (B25) vêm dos relatórios."""
import json
import sys
from pathlib import Path

import openpyxl

wb = openpyxl.load_workbook(sys.argv[1], data_only=True, read_only=True)
rows = list(wb["Dados agregados"].iter_rows(values_only=True))
titles, head, body = rows[2], rows[3], rows[4:]

def bloco(titulo):
    i = titles.index(titulo); j = i
    while j < len(head) and head[j]: j += 1
    return [dict(zip(head[i:j], r[i:j])) for r in body if r[i] is not None]

def agrega(titulo, campo, ordem):
    out = {}
    for r in bloco(titulo):
        if r[campo] not in ordem: continue
        for base in ("Todas", r["Base"]):
            c = out.setdefault(base, {k: [0, 0] for k in ordem})[r[campo]]
            c[0] += r["Malignas"]; c[1] += r["Lesões"]
    return out

dados = {
  "idade": agrega("B13 idade", "Faixa etária", ["<30", "30-44", "45-59", "60-74", "75+"]),
  "sexo": agrega("B13 sexo", "Sexo", ["Feminino", "Masculino"]),
  "regiao": agrega("B13 região", "Região do corpo", ["Cabeça e pescoço", "Membros superiores", "Membros inferiores", "Tronco", "Palmas e plantas", "Genital/oral"]),
  "biopsia": {"Derm7pt": [[291, 983], [0, 0]], "HAM10000": [[1169, 7470], [1169, 3085]], "ISIC 2019": [[2066, 4377], [0, 0]],
              "MILK10k": [[3748, 5153], [3719, 4942]], "PAD-UFES-20": [[1477, 1891], [985, 1047]], "Todas": [[8751, 19874], [5873, 9074]]},
  # base, modalidade, VP, FN, VN, FP (por imagem, conjunto de teste)
  "triagem": [["HAM10000", "HAM derm.", 253, 43, 1123, 78], ["ISIC 2019", "ISIC derm.", 940, 177, 898, 250],
              ["MILK10k", "MILK clínica", 548, 15, 115, 95], ["MILK10k", "MILK derm.", 543, 20, 138, 72],
              ["PAD-UFES-20", "PAD clínica", 250, 2, 61, 10]],
}
HTML = """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Painel DermaCheck</title><style>
body{font:15px system-ui,sans-serif;margin:24px;background:#f7f5f0;color:#14213d}h1{margin:0 0 8px}h2{font-size:16px;margin:0 0 4px}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:16px;margin-top:16px}.c{background:#fff;border-radius:10px;padding:16px}
.r{display:grid;grid-template-columns:150px 1fr 130px;gap:8px;align-items:center;margin:6px 0}.b{height:16px;background:#1f5c7a;border-radius:3px}
.n,small{color:#4a5568;font-size:13px}select{font:inherit;padding:4px}</style>
<h1>Painel DermaCheck</h1><label>Base: <select id="f"></select></label>
<p><small>Uso acadêmico. "Maligno" inclui pré-malignidade. Proporções das amostras, não risco individual.</small></p><div class="g" id="g"></div><script>
const D=__DADOS__, pct=v=>(100*v).toFixed(1).replace('.',',')+'%';
function card(t,linhas,nota){const h=linhas.filter(l=>l[2]>0).map(([r,k,n])=>`<div class="r"><span>${r}</span><div><div class="b" style="width:${100*k/n}%"></div></div><span>${pct(k/n)} <span class="n">(${k}/${n})</span></span></div>`).join('');
 return `<div class="c"><h2>${t}</h2>${h||'<p class="n">Sem dado para esta base.</p>'}<small>${nota}</small></div>`}
function desenha(){const b=f.value, por=o=>Object.entries(o[b]||{}).map(([r,[k,n]])=>[r,k,n]);
 const tri=D.triagem.filter(t=>b=='Todas'||t[0]==b), bio=D.biopsia[b];
 g.innerHTML=card('% malignas por faixa etária',por(D.idade),'Base limpa. Derm7pt não tem idade.')
 +card('% malignas por sexo',por(D.sexo),'Base limpa.')+card('% malignas por região do corpo',por(D.regiao),'Base limpa. Poucos casos em genital/oral.')
 +card('% malignas: todas e só com biópsia',bio?[['Todas as lesões',...bio[0]],['Com biópsia',...bio[1]]]:[],'B17.')
 +card('Sensibilidade por origem e modalidade',tri.map(t=>[t[1],t[2],t[2]+t[3]]),'B24. Modelo em produção, por imagem.')
 +card('Especificidade por origem e modalidade',tri.map(t=>[t[1],t[4],t[4]+t[5]]),'B24. Modelo em produção, por imagem.')
 +card('Especificidade por fototipo',b=='Todas'?[['I–II',191,339],['III–IV',83,179],['V–VI',15,43]]:[],'B25. Auditoria separada no Fitzpatrick17k; aparece só em "Todas".')}
['Todas','Derm7pt','HAM10000','ISIC 2019','MILK10k','PAD-UFES-20'].forEach(b=>f.add(new Option(b)));f.onchange=desenha;desenha();
</script></html>"""
Path("painel_dermacheck.html").write_text(HTML.replace("__DADOS__", json.dumps(dados, ensure_ascii=False)), encoding="utf-8")
