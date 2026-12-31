"""Painel DermaCheck (cartão B29). Uso: python painel_dermacheck.py Analises_B12_B14_tabelas_dinamicas.xlsx
Gera painel_dermacheck.html (abre no navegador, sem internet). Idade, sexo e região vêm da planilha agregada
(19.874 lesões documentadas); confirmação por biópsia (B17), triagem (B24) e fototipo (B25) vêm dos relatórios."""

import csv
import json
import sys
from pathlib import Path

import openpyxl

aqui = Path(__file__).resolve().parent
planilha = (
    Path(sys.argv[1]) if len(sys.argv) > 1 else aqui / "Analises_B12_B14_tabelas_dinamicas.xlsx"
)
wb = openpyxl.load_workbook(planilha, data_only=True, read_only=True)
rows = list(wb["Dados agregados"].iter_rows(values_only=True))
wb.close()
titles, head, body = rows[2], rows[3], rows[4:]


def bloco(titulo):
    i = titles.index(titulo)
    j = i
    while j < len(head) and head[j]:
        j += 1
    return [dict(zip(head[i:j], r[i:j])) for r in body if r[i] is not None]


def agrega(titulo, campo, ordem):
    out = {}
    for r in bloco(titulo):
        if r[campo] not in ordem:
            continue
        for base in ("Todas", r["Base"]):
            c = out.setdefault(base, {k: [0, 0] for k in ordem})[r[campo]]
            c[0] += r["Malignas"]
            c[1] += r["Lesões"]
    return out


dados = {
    "idade": agrega("B13 idade", "Faixa etária", ["<30", "30-44", "45-59", "60-74", "75+"]),
    "sexo": agrega("B13 sexo", "Sexo", ["Feminino", "Masculino"]),
    "regiao": agrega(
        "B13 região",
        "Região do corpo",
        [
            "Cabeça e pescoço",
            "Membros superiores",
            "Membros inferiores",
            "Tronco",
            "Palmas e plantas",
            "Genital/oral",
        ],
    ),
}
nomes = {
    "TOTAL": "Todas",
    "derm7pt": "Derm7pt",
    "ham10000": "HAM10000",
    "isic2019": "ISIC 2019",
    "milk10k": "MILK10k",
    "pad_ufes20": "PAD-UFES-20",
    "fitzpatrick17k": "Fitzpatrick17k",
}
b17 = aqui.parent / "ENTREGA_FINAL_PEDRO_B15_B16_B17/04_B17_Analises_Comparativas"
b24 = aqui.parent / "ENTREGA_GILMAR_B22_B26"


def ler(arquivo, sep=";"):
    with arquivo.open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream, delimiter=sep))


dados["biopsia"] = {}
for r in ler(b17 / "geral_documentadas.csv", ","):
    chave = nomes[r["base"]]
    par = dados["biopsia"].setdefault(chave, [[0, 0], [0, 0]])
    par[["todas", "biopsia"].index(r["recorte"])] = [int(r["malignas"]), int(r["alvos_conhecidos"])]
dados["triagem"] = []
for r in ler(b24 / "B24_matrizes.csv"):
    if r["modelo"] == "producao" and r["base"] != "total":
        nome = nomes[r["base"]]
        rotulo = nome + (" clínica" if r["modalidade"] == "clinica" else " derm.")
        dados["triagem"].append([nome, rotulo, *[int(r[k]) for k in ("VP", "FN", "VN", "FP")]])
dados["foto"] = [
    [r["grupo_fototipo"], int(r["esp_num"]), int(r["esp_den"])]
    for r in ler(b24 / "B25_fototipos.csv")
    if r["modelo"] == "producao" and r["grupo_fototipo"] != "todos"
]
if dados["biopsia"]["Todas"] != [[8751, 19874], [5873, 9074]] or len(dados["triagem"]) != 5:
    raise ValueError("Revisar recorte B17 e modelo B24")
HTML = """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Painel DermaCheck</title><style>
body{font:15px system-ui,sans-serif;margin:24px;background:#f7f5f0;color:#14213d}h1{margin:0 0 8px}h2{font-size:16px;margin:0 0 4px}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,455px),1fr));gap:16px;margin-top:16px}.c{background:#fff;border-radius:10px;padding:16px}
.r{display:grid;grid-template-columns:minmax(110px,1fr) 1fr minmax(144px,1fr);gap:8px;align-items:center;margin:6px 0}.b{height:16px;background:#1f5c7a;border-radius:3px}
.n,small{color:#4a5568;font-size:13px}select{font:inherit;padding:4px}@media(max-width:520px){body{margin:10px}.r{grid-template-columns:1fr 1fr}.r>div{grid-row:2;grid-column:1/-1}} </style>
<h1>Painel DermaCheck</h1><label>Base: <select id="f"></select></label>
<p><small>B29 · Uso acadêmico. Perfis de B13 pela primeira foto. B17 por lesão documentada. B24 e B25 por imagem, com auditorias distintas. "Maligno" inclui pré-malignidade. Proporções das amostras, não risco individual.</small></p><div class="g" id="g"></div><script>
const D=__DADOS__, pct=v=>(100*v).toFixed(1).replace('.',',')+'%';
function card(t,linhas,nota){const h=linhas.filter(l=>l[2]>0).map(([r,k,n])=>`<div class="r"><span>${r}</span><div><div class="b" style="width:${100*k/n}%"></div></div><span>${pct(k/n)} <span class="n">(${k}/${n})</span></span></div>`).join('');
 return `<div class="c"><h2>${t}</h2>${h||'<p class="n">Sem dado para esta base.</p>'}<small>${nota}</small></div>`}
const f=document.getElementById('f'),g=document.getElementById('g');
function leitura(t,rows,nota){
 const ok=rows.filter(r=>r[2]>0);
 const top=ok.sort((a,b)=>b[1]/b[2]-a[1]/a[2])[0];
 const frase=top ? 'Maior proporção observada em '+top[0]+' ('+pct(top[1]/top[2])+'). ' : '';
 return card(t,rows,frase+nota);
}
function desenha(){
 const b=f.value, por=o=>Object.entries(o[b]||{}).map(([r,[k,n]])=>[r,k,n]);
 const tri=D.triagem.filter(t=>b=='Todas'||t[0]==b), bio=D.biopsia[b];
 const testes=tri.flatMap(t=>[['Sens. '+t[1],t[2],t[2]+t[3]],['Espec. '+t[1],t[4],t[4]+t[5]]]);
 const selecao=bio[1][1] ? 'Só os confirmados entram na segunda barra. A seleção muda a composição dos casos.' : 'Não há casos com biópsia no recorte documentado desta fonte.';
 g.innerHTML=leitura('Alvo positivo por faixa etária',por(D.idade),'Sem idade válida, a unidade fica fora do cálculo.')
 +leitura('Alvo positivo por sexo',por(D.sexo),'A composição por sexo varia por fonte.')
 +leitura('Alvo positivo por região',por(D.regiao),'Avalie o tamanho de cada grupo antes de comparar.')
 +card('Todas as lesões e recorte com biópsia',[['Todas as lesões',...bio[0]],['Com biópsia',...bio[1]]],selecao)
 +card('Triagem por imagem em produção',testes,'Sensibilidade mede acertos nos positivos. Especificidade mede acertos nos negativos. Compare cada métrica entre modalidades.')
 +card('Especificidade por fototipo',['Todas','Fitzpatrick17k'].includes(b)?D.foto:[],'Auditoria separada da Fitzpatrick17k. A estimativa V–VI usa apenas 43 negativos e tem maior incerteza.');
}
Object.keys(D.biopsia).sort().forEach(b=>f.add(new Option(b,b,b=='Todas',b=='Todas')));
f.value='Todas'; f.onchange=desenha; desenha();
</script></html>"""
(aqui / "painel_dermacheck.html").write_text(
    HTML.replace("__DADOS__", json.dumps(dados, ensure_ascii=False)), encoding="utf-8", newline="\n"
)
