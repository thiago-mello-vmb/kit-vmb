# -*- coding: utf-8 -*-
"""Mede, no Chrome sem janela (1920x1080, ?static=1), a folga de cada slide do deck do closerbase.
folga: área útil do <main> (sem o padding de 44/40 px) menos a altura do conteúdo, em px de layout.
margem: folga negativa; o conteúdo, centrado, entra no padding (metade em cima, metade embaixo) sem sair do <main>.
ESTOURA: o conteúdo passa do <main> e encosta no cabeçalho ou no rodapé (folga abaixo de -80).
corte: algum texto cortado por overflow (inclui <td> com reticências) ou fora do slide.
Complementa o audita_ds.py, que não vê o conteúdo centrado que entra no padding nem célula de tabela cortada com reticências.
Feito na revisão do comparativo de coberturas (14/11/2026) e guardado aqui a pedido da central de método (15/11/2026).
Uso: python3 checa.py deck.html"""
import json, pathlib, re, shutil, subprocess, sys, tempfile

CHROME = next((c for c in [__import__("os").environ.get("CHROME", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                          __import__("shutil").which("google-chrome") or "", __import__("shutil").which("chromium") or "",
                          __import__("shutil").which("chromium-browser") or ""] if c and __import__("os").path.exists(c)), "google-chrome")  # kit: acha o Chrome em Mac e Linux
JS = """<script>window.addEventListener('load',async()=>{await document.fonts.ready;
const S=[...document.querySelectorAll('#deck > section')];S.forEach(s=>s.setAttribute('data-deck-active',''));
document.querySelectorAll('#deck *').forEach(e=>{e.style.animation='none';e.style.transition='none';});
await new Promise(r=>setTimeout(r,800));
const out=[];S.forEach((s,i)=>{const R=s.getBoundingClientRect();const m=s.querySelector('main');const r={n:i+1,folga:null,cortes:[],fora:[]};
if(m&&m.firstElementChild){const cs=getComputedStyle(m);const util=m.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom);
const h=m.firstElementChild.offsetHeight;r.folga=Math.round(util-h);r.util=Math.round(util);r.alto=Math.round(h);}
s.querySelectorAll('*').forEach(e=>{if(![...e.childNodes].some(c=>c.nodeType===3&&c.textContent.trim()))return;
const b=e.getBoundingClientRect();if(!b.width)return;
if(b.right>R.right+2||b.bottom>R.bottom+2||b.left<R.left-2||b.top<R.top-2)r.fora.push(e.textContent.trim().slice(0,50));
const ov=getComputedStyle(e).overflowX;if(ov!=='visible'&&e.scrollWidth>e.clientWidth+1)r.cortes.push(e.textContent.trim().slice(0,60));});
out.push(r);});
document.body.setAttribute('data-checa',JSON.stringify(out));});</script>"""

deck = pathlib.Path(sys.argv[1]).resolve()
tmp = pathlib.Path(tempfile.mkdtemp())
try:
    (tmp / "c.html").write_text(deck.read_text(encoding="utf-8").replace("</body>", JS + "</body>"), encoding="utf-8")
    dom = subprocess.run([CHROME, "--headless", "--disable-gpu", "--use-mock-keychain", "--window-size=1920,1080", "--virtual-time-budget=15000",
                          f"--user-data-dir={tmp / 'u'}", "--dump-dom", f"file://{tmp / 'c.html'}?static=1"],
                         capture_output=True, text=True, timeout=240).stdout
    m = re.search(r'data-checa="([^"]*)"', dom)
    res = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
finally:
    shutil.rmtree(tmp, ignore_errors=True)
ruins = 0
for r in res:
    st = []
    if r["folga"] is not None and r["folga"] < -80:
        st.append(f"ESTOURA {-r['folga'] - 80} px além do main")
    elif r["folga"] is not None and r["folga"] < 0:
        st.append(f"margem: entra {-r['folga'] // 2} px no padding de cima e de baixo")
    if r["cortes"]:
        st.append("corte: " + " | ".join(r["cortes"][:4]))
    if r["fora"]:
        st.append("fora do slide: " + " | ".join(r["fora"][:4]))
    ruins += any(x.startswith(("ESTOURA", "corte", "fora")) for x in st)
    print(f"{r['n']:02d}  folga {r['folga'] if r['folga'] is not None else '-':>5}  {'; '.join(st) if st else 'ok'}")
print(f"{len(res)} slides · {ruins} com problema")
