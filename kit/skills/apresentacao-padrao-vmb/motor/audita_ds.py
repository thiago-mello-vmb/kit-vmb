#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revisão contra o design system (14/11/2026).

O método é o da auditoria final do projeto Venezianico (Asimov, curso de Astro): conferir a peça inteira contra o
design system, apontar só o que desviou e corrigir com patch cirúrgico, sem inventar linguagem visual nova.
Aqui o design system é um DESIGN.md com um bloco ```json de regras (cores, fontes, pesos, filetes, barras e papéis).

Este script NÃO corrige nada. Ele lê o HTML gerado e aponta:
  - bloqueante: section com position:relative inline, cor fora da paleta, fonte ou peso fora, texto estourando;
  - importante: papel tipográfico fora do tamanho, filete ou barra fora do padrão, peso do HTML, número de slides;
  - opcional: o mesmo jeito de texto em tamanhos vizinhos (pode ser acaso), para o revisor olhar.
Com --tela, tira a foto de cada slide (?static=1), confere estouro no Chrome e monta as folhas de contato.

Somadas em 19/11/2026, do "portão" da skill design-taste-frontend (taste-skill, MIT), só as que servem aos decks:
  - importante: um fato, uma redação (o mesmo valor em R$ ou % escrito igual em todos os slides);
  - importante, só com --tela: margens iguais (o conteúdo começa e termina à mesma distância das duas bordas;
    slide com sangria de um lado só fica fora da conta). Tolerância no DESIGN.md: "margem_tolerancia_px" (padrão 40);
  - opcional: o que se mexe sem parar precisa de um jeito de parar (acessibilidade, WCAG 2.2.2).

Uso: python3 audita_ds.py DESIGN.md deck.html [--tela pasta_fotos] [--relatorio saida.md]
Python 3.9: sem barra invertida dentro de expressão de f-string."""
import sys, re, json, pathlib, datetime, collections, subprocess, tempfile, shutil, os
from html.parser import HTMLParser

CHROME = next((c for c in [__import__("os").environ.get("CHROME", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                          __import__("shutil").which("google-chrome") or "", __import__("shutil").which("chromium") or "",
                          __import__("shutil").which("chromium-browser") or ""] if c and __import__("os").path.exists(c)), "google-chrome")  # kit: acha o Chrome em Mac e Linux
NIVEIS = ["bloqueante", "importante", "opcional"]


# ---------------------------------------------------------------- leitura
def regras(design_md):
    t = pathlib.Path(design_md).read_text(encoding="utf-8")
    m = re.findall(r"```json\s*(\{.*?\})\s*```", t, re.S)
    if not m:
        sys.exit("O DESIGN.md não tem o bloco ```json de regras.")
    return json.loads(m[-1])


def estilo(s):
    out = {}
    for parte in (s or "").split(";"):
        if ":" in parte:
            k, v = parte.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def cor_norm(c):
    c = c.strip()
    return c.upper() if c.startswith("#") else re.sub(r"\s+", "", c.lower())


class Leitor(HTMLParser):
    """Separa os slides (os <section> do #deck) e guarda cada elemento: slide, tag, estilo, atributos e um trecho do texto."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.dentro = False; self.prof = 0; self.n = 0
        self.slides = []      # (n, rótulo, estilo do section)
        self.els = []         # dicts
        self.pilha = []
        self.textos = collections.defaultdict(list)   # n -> todos os trechos de texto do slide (19/11/2026)
        self.codigo = 0       # dentro de <script> ou <style>

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.codigo += 1
        if tag == "div" and a.get("id") == "deck":
            self.dentro = True
            return
        if not self.dentro:
            return
        if tag == "section":
            if self.prof == 0:
                self.n += 1
                self.slides.append((self.n, a.get("data-label", ""), estilo(a.get("style", ""))))
            self.prof += 1
        if self.n == 0:
            return
        el = {"n": self.n, "tag": tag, "st": estilo(a.get("style", "")), "a": a, "txt": ""}
        self.els.append(el)
        if tag not in ("img", "br", "hr", "input", "meta", "link", "source", "path", "circle", "rect", "line", "image", "polygon", "polyline", "ellipse"):
            self.pilha.append(el)

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.codigo:
            self.codigo -= 1
        if not self.dentro:
            return
        if tag == "section":
            self.prof -= 1
        for i in range(len(self.pilha) - 1, -1, -1):
            if self.pilha[i]["tag"] == tag:
                del self.pilha[i:]
                break

    def handle_data(self, d):
        if self.dentro and self.prof > 0 and not self.codigo and d.strip():
            self.textos[self.n].append(" ".join(d.split()))
        if self.pilha and d.strip():
            el = self.pilha[-1]
            if len(el["txt"]) < 70:
                el["txt"] = (el["txt"] + " " + d.strip()).strip()[:70]


def le(deck):
    src = pathlib.Path(deck).read_text(encoding="utf-8")
    src = re.sub(r"data:image/[a-z+]+;base64,[A-Za-z0-9+/=]+", "IMG", src)
    p = Leitor(); p.feed(src)
    return p


# ---------------------------------------------------------------- conferências
def confere(R, deck):
    p = le(deck)
    rot = {n: r for n, r, _ in p.slides}
    achados = []
    ok = []

    def acha(nivel, regra, n, detalhe, sugestao=""):
        achados.append({"nivel": nivel, "regra": regra, "n": n, "rotulo": rot.get(n, ""), "detalhe": detalhe, "sugestao": sugestao})

    def onde(el):
        return ("“" + el["txt"] + "”") if el["txt"] else "<" + el["tag"] + ">"

    # 1. section com position:relative inline (só o 1º slide pode)
    rel = [n for n, _, st in p.slides if st.get("position") == "relative" and n > 1]
    for n in rel:
        acha("bloqueante", "position:relative inline no <section>", n, "o slide escondido ocupa espaço e empurra os seguintes para baixo na tela",
             "tirar o position do style do <section>; o CSS do deck já põe position:absolute")
    if not rel:
        ok.append("Nenhum <section> com position:relative inline.")

    # 2. cores, fontes e pesos
    pal = {cor_norm(c) for c in R["cores"]}
    rgb = R.get("sobreposicao_rgb", "")
    fora_cor = collections.defaultdict(list)
    fora_fam = collections.defaultdict(list)
    fora_peso = collections.defaultdict(list)
    for el in p.els:
        vals = " ".join(list(el["st"].values()) + [el["a"].get(k, "") for k in ("fill", "stroke", "stop-color", "color")])
        for c in re.findall(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b|rgba?\([^)]*\)", vals):
            cn = cor_norm(c)
            if cn.startswith("#"):
                if cn not in pal:
                    fora_cor[cn].append(el)
            elif not cn.startswith("rgba(" + rgb + ","):
                fora_cor[cn].append(el)
        fam = el["st"].get("font-family") or el["a"].get("font-family")
        if fam and fam.replace(" ", "") not in [f.replace(" ", "") for f in R["familias"]]:
            fora_fam[fam].append(el)
        pw = el["st"].get("font-weight") or el["a"].get("font-weight")
        if pw and pw not in R["pesos"]:
            fora_peso[pw].append(el)
    for c, els in fora_cor.items():
        ns = sorted({e["n"] for e in els})
        acha("bloqueante" if len(ns) > 2 else "importante", "Cor fora da paleta", ns[0],
             f"{c} em {len(els)} elemento(s), slides {', '.join(map(str, ns))} (ex.: {onde(els[0])})",
             "trocar pelo token do mesmo papel no DESIGN.md")
    if not fora_cor:
        ok.append(f"Todas as cores estão na paleta ({len(pal)} tokens) e as sobreposições são o escuro com transparência.")
    for f, els in fora_fam.items():
        acha("bloqueante", "Fonte fora do padrão", els[0]["n"], f"{f} em {len(els)} elemento(s)", "Montserrat ou Inter")
    if not fora_fam:
        ok.append("Só Montserrat e Inter.")
    for w, els in fora_peso.items():
        ns = sorted({e["n"] for e in els})
        acha("importante", "Peso fora do padrão", ns[0], f"peso {w} em {len(els)} elemento(s), slides {', '.join(map(str, ns))} (ex.: {onde(els[0])})",
             "usar 500, 600 ou 700")
    if not fora_peso:
        ok.append("Só os pesos " + ", ".join(R["pesos"]) + ".")

    # 3. papéis tipográficos
    for papel in R.get("papeis", []):
        alvo = [el for el in p.els if (not papel.get("tag") or el["tag"] == papel["tag"])
                and all(cor_norm(el["st"].get(k, "")) == cor_norm(v) if k == "color" else el["st"].get(k) == v
                        for k, v in papel["tem"].items())]
        erros = 0
        for el in alvo:
            for k, permitidos in papel["confere"].items():
                v = el["st"].get(k)
                if v is None:
                    continue
                if (cor_norm(v) if k == "color" else v) not in [cor_norm(x) if k == "color" else x for x in permitidos]:
                    erros += 1
                    acha("importante", f"Papel “{papel['nome']}”", el["n"], f"{k} {v} em {onde(el)}", f"usar {' ou '.join(permitidos)}")
        if alvo and not erros:
            ok.append(f"{papel['nome']}: {len(alvo)} ocorrência(s), todas no padrão.")
        elif not alvo:
            ok.append(f"{papel['nome']}: nenhuma ocorrência encontrada (confira se o papel ainda existe).")

    # 4. filetes (bordas de destaque) e barras de título
    perm = set(R.get("filetes_px", []))
    exc = {(e["lado"], e["px"]) for e in R.get("filetes_excecao", [])}
    errf = 0
    for el in p.els:
        for lado in ("border", "border-left", "border-top", "border-right", "border-bottom"):
            v = el["st"].get(lado)
            m = re.match(r"(\d+)px\s+solid", v or "")
            if m:
                px = int(m.group(1))
                if px not in perm and (lado, px) not in exc:
                    errf += 1
                    acha("importante", "Filete fora do padrão", el["n"], f"{lado} {px}px em {onde(el)}",
                         f"filete de {' ou '.join(map(str, sorted(perm)))} px")
    if not errf:
        ok.append("Filetes no padrão (" + ", ".join(f"{x} px" for x in sorted(perm)) + ").")
    barras = {tuple(b) for b in R.get("barras", [])}
    errb = 0
    nb = 0
    for el in p.els:
        st = el["st"]
        if el["tag"] == "div" and cor_norm(st.get("background", "")) == cor_norm("#12B6D3") and st.get("width", "").endswith("px") and st.get("height", "").endswith("px"):
            w, h = int(float(st["width"][:-2])), int(float(st["height"][:-2]))
            if h <= 6:
                nb += 1
                if (w, h) not in barras:
                    errb += 1
                    acha("importante", "Barra de título fora do padrão", el["n"], f"{w}×{h}", "120×5 embaixo de título; 140×4 embaixo de frase")
    if nb and not errb:
        ok.append(f"Barras de título no padrão ({nb}).")

    # 5. regras técnicas
    mb = pathlib.Path(deck).stat().st_size / 1e6
    if mb > R.get("limite_html_mb", 99):
        acha("importante", "HTML pesado", 0, f"{mb:.1f} MB (limite {R['limite_html_mb']} MB): pode não abrir no celular ou no navegador de quem apresenta",
             "fotos menores ou mais comprimidas (decidir com o palestrante: mexe na nitidez no projetor)")
    else:
        ok.append(f"HTML com {mb:.1f} MB, abaixo de {R.get('limite_html_mb')} MB.")
    if R.get("slides") and len(p.slides) != R["slides"]:
        acha("importante", "Número de slides mudou", 0, f"{len(p.slides)} slides (o padrão é {R['slides']})",
             "se foi de propósito, atualizar o DESIGN.md e o roteiro de bolso")
    else:
        ok.append(f"{len(p.slides)} slides, como no padrão.")

    # 6. opcional: o mesmo jeito de texto em tamanhos vizinhos (pode ser acaso)
    grupos = collections.defaultdict(lambda: collections.defaultdict(list))
    for el in p.els:
        st = el["st"]
        fs = st.get("font-size", "")
        if not fs.endswith("px") or not el["txt"]:
            continue
        chave = (el["tag"], st.get("font-family", "herdada"), st.get("font-weight", "400"), cor_norm(st.get("color", "herdada")),
                 st.get("text-transform", ""), st.get("line-height", ""), st.get("letter-spacing", ""))
        grupos[chave][float(fs[:-2])].append(el)
    for chave, tams in grupos.items():
        ts = sorted(tams)
        for a, b in zip(ts, ts[1:]):
            if 0 < b - a <= 2:
                ea, eb = tams[a][0], tams[b][0]
                acha("opcional", "Mesmo jeito, tamanhos vizinhos", eb["n"],
                     f"{chave[0]} {chave[2]} {chave[3]}: {a:g}px (slide {ea['n']}, {onde(ea)}) e {b:g}px (slide {eb['n']}, {onde(eb)})",
                     "se for o mesmo papel, usar um tamanho só")

    # 7. um fato, uma redação (19/11/2026, taste-skill): o mesmo valor escrito de jeitos diferentes
    formas = collections.defaultdict(lambda: collections.defaultdict(set))   # valor -> forma escrita -> slides
    for n, partes in p.textos.items():
        for valor, forma in numeros_escritos(" ".join(partes)):
            formas[valor][forma].add(n)
    nfat = 0
    for valor, fs in formas.items():
        if len(fs) < 2:
            continue
        nfat += 1
        itens = sorted(fs.items(), key=lambda kv: min(kv[1]))
        desc = "; ".join(f"“{f}” (slide{'s' if len(ns) > 1 else ''} {', '.join(map(str, sorted(ns)))})" for f, ns in itens)
        acha("importante", "Um fato, uma redação", min(min(ns) for ns in fs.values()), desc,
             "escrever igual em todos os slides; se forem fatos diferentes com o mesmo valor, ignore")
    if not nfat:
        ok.append(f"Um fato, uma redação: {len(formas)} valor(es) em R$ ou %, cada um escrito de um jeito só.")

    # 8. o que se mexe sem parar (19/11/2026, WCAG 2.2.2): precisa de um jeito de parar
    src = pathlib.Path(deck).read_text(encoding="utf-8")
    laco = []
    for bloco in re.findall(r"<style[^>]*>(.*?)</style>", src, re.S):
        for sel, corpo in re.findall(r"([^{}]+)\{([^{}]*\binfinite\b[^{}]*)\}", bloco):
            laco.append("CSS " + " ".join(sel.split())[:60])
    for el in p.els:
        if "infinite" in " ".join(el["st"].values()):
            laco.append(f"slide {el['n']}: animação em laço em {onde(el)}")
        if el["a"].get("data-anima", "").startswith("orbita-viva"):
            laco.append(f"slide {el['n']}: órbita que gira enquanto o slide está aberto")
    if laco:
        reduz = "prefers-reduced-motion" in src
        acha("opcional", "Movimento sem fim (WCAG 2.2.2)", 0, "; ".join(sorted(set(laco))[:6]),
             "o que se mexe por mais de 5 s precisa de um jeito de parar: parar sozinho depois de uma volta ou uma tecla de pausa"
             + ("; o “reduzir movimento” do sistema já para" if reduz else ""))
    else:
        ok.append("Nada se mexe sem fim (WCAG 2.2.2).")
    return p, achados, ok


# ---------------------------------------------------------------- um fato, uma redação (19/11/2026)
MULT = {"mil": 1e3, "mi": 1e6, "milhão": 1e6, "milhões": 1e6, "bi": 1e9, "bilhão": 1e9, "bilhões": 1e9}
RE_REAIS = re.compile(r"R\$\s?(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(?:\s?(milhões|milhão|mil|mi|bilhões|bilhão|bi)\b)?")
RE_REAIS_EXT = re.compile(r"\b(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?\s(milhões|milhão|mil|bilhões|bilhão)\s+de\s+reais\b")
RE_PCT = re.compile(r"\b(\d+)(?:,(\d+))?(\s?%|\s+por\s+cento\b)")


def _num(inteiro, dec):
    return float(inteiro.replace(".", "") + ("." + dec if dec else ""))


def numeros_escritos(texto):
    """(valor normalizado, forma escrita) de cada valor em reais ou em porcentagem do texto."""
    t = " ".join(texto.replace(" ", " ").split())
    out = []
    for m in RE_REAIS.finditer(t):
        v = _num(m.group(1), m.group(2)) * MULT.get(m.group(3) or "", 1)
        out.append((("R$", round(v, 2)), m.group(0)))
    for m in RE_REAIS_EXT.finditer(t):
        if t[max(0, m.start() - 3):m.start()].strip().endswith("R$"):
            continue
        v = _num(m.group(1), m.group(2)) * MULT[m.group(3)]
        out.append((("R$", round(v, 2)), m.group(0)))
    for m in RE_PCT.finditer(t):
        out.append((("%", _num(m.group(1), m.group(2))), m.group(0)))
    return out


# ---------------------------------------------------------------- tela (Chrome)
JS_ESTOURO = """<script>window.addEventListener('load',async()=>{await document.fonts.ready;
const S=[...document.querySelectorAll('#deck > section')];S.forEach(s=>s.setAttribute('data-deck-active',''));
document.querySelectorAll('#deck *').forEach(e=>{e.style.animation='none';});await new Promise(r=>setTimeout(r,600));
const out=[];S.forEach((s,i)=>{const R=s.getBoundingClientRect();const m=s.querySelector('main');
if(m){const o=m.scrollHeight-m.clientHeight,w=m.scrollWidth-m.clientWidth;if(o>1||w>1)out.push([i+1,'conteúdo maior que a área: +'+o+' px na altura, +'+w+' px na largura']);}
s.querySelectorAll('p,span,h1,h2,h3,figcaption,strong,em,b').forEach(e=>{if(![...e.childNodes].some(c=>c.nodeType===3&&c.textContent.trim()))return;
const r=e.getBoundingClientRect();if(!r.width)return;
if(r.right>R.right+2||r.bottom>R.bottom+2||r.left<R.left-2||r.top<R.top-2)out.push([i+1,'texto fora do slide: “'+e.textContent.trim().slice(0,50)+'”']);
if(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflow!=='visible')out.push([i+1,'texto cortado: “'+e.textContent.trim().slice(0,50)+'”']);});});
document.body.setAttribute('data-estouro',JSON.stringify(out));
const marg=[];S.forEach((s,i)=>{const R=s.getBoundingClientRect();const m=s.querySelector('main')||s;let L=1e9,D=-1e9,se=false,sd=false;
const soma=r=>{if(r.width<4||r.height<4)return;const e0=r.left<=R.left+2,d0=r.right>=R.right-2;if(e0||d0){if(e0&&!d0)se=true;if(d0&&!e0)sd=true;return;}L=Math.min(L,r.left);D=Math.max(D,r.right);};
m.querySelectorAll('*').forEach(e=>{if(e.ownerSVGElement||e.closest('header,footer,.hud'))return;const cs=getComputedStyle(e);
if(cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)===0)return;const t=e.tagName.toLowerCase();
const bw=['Top','Right','Bottom','Left'].some(k=>parseFloat(cs['border'+k+'Width'])>0&&cs['border'+k+'Style']!=='none');
const bg=(cs.backgroundColor!=='rgba(0, 0, 0, 0)'&&cs.backgroundColor!=='transparent')||cs.backgroundImage!=='none';
const tx=[...e.childNodes].some(c=>c.nodeType===3&&c.textContent.trim());
if(bg||bw||cs.boxShadow!=='none'||tx||['img','svg','video','canvas'].includes(t))soma(e.getBoundingClientRect());});
if(L<1e9)marg.push([i+1,Math.round(L-R.left),Math.round(R.right-D),se,sd]);});
document.body.setAttribute('data-margens',JSON.stringify(marg));});</script>"""


def tela(deck, pasta, nslides):
    pasta = pathlib.Path(pasta); pasta.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        src = pathlib.Path(deck).read_text(encoding="utf-8")
        # nas fotos, a barra de botões (HUD) some: ela não é do slide e às vezes cobria a logo do rodapé
        (tmp / "deck.html").write_text(src.replace("</head>", "<style>.hud{display:none!important}</style></head>", 1), encoding="utf-8")
        (tmp / "chk.html").write_text(src.replace("</body>", JS_ESTOURO + "</body>"), encoding="utf-8")
        dom = subprocess.run([CHROME, "--headless", "--disable-gpu", "--use-mock-keychain", "--window-size=1920,1080", "--virtual-time-budget=15000",
                              f"--user-data-dir={tmp / 'u0'}", "--dump-dom", f"file://{tmp / 'chk.html'}?static=1"],
                             capture_output=True, text=True, timeout=180).stdout
        m = re.search(r'data-estouro="([^"]*)"', dom)
        estouro = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&")) if m else None
        m = re.search(r'data-margens="([^"]*)"', dom)
        tela.margens = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&")) if m else None
        import time
        procs = []
        for n in range(1, nslides + 1):
            procs.append(subprocess.Popen([CHROME, "--headless", "--disable-gpu", "--use-mock-keychain", "--hide-scrollbars", "--window-size=1920,1080",
                                           "--virtual-time-budget=4000", f"--user-data-dir={tmp / ('u' + str(n))}",
                                           f"--screenshot={pasta / ('%02d.png' % n)}", f"file://{tmp / 'deck.html'}?static=1#{n}"],
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
            while len([x for x in procs if x.poll() is None]) >= 6:
                time.sleep(0.2)
        for x in procs:
            x.wait(timeout=120)
        folhas = folha_contato(pasta)
        return estouro, folhas
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def folha_contato(pasta, por_folha=12, cols=3):
    from PIL import Image, ImageDraw
    fs = sorted(pathlib.Path(pasta).glob("[0-9][0-9].png"))
    w, h = 800, 450
    saidas = []
    for k in range(0, len(fs), por_folha):
        parte = fs[k:k + por_folha]
        rows = (len(parte) + cols - 1) // cols
        im = Image.new("RGB", (cols * (w + 12), rows * (h + 40)), "#2B2F33")
        d = ImageDraw.Draw(im)
        for i, f in enumerate(parte):
            r, c = divmod(i, cols)
            im.paste(Image.open(f).convert("RGB").resize((w, h)), (c * (w + 12), r * (h + 40) + 34))
            d.text((c * (w + 12) + 8, r * (h + 40) + 10), "slide " + f.stem, fill="#FFFFFF")
        out = pathlib.Path(pasta) / f"folha-{k // por_folha + 1}.png"
        im.save(out); saidas.append(out)
    return saidas


# ---------------------------------------------------------------- relatório
def margens(R, marg, achados, ok):
    """Margens iguais (19/11/2026, taste-skill): o conteúdo começa e termina à mesma distância das duas bordas."""
    tol = R.get("margem_tolerancia_px", 40)
    fora, sangria, iguais = 0, 0, 0
    for n, esq, dir_, se, sd in marg:
        if se != sd:   # imagem ou bloco encostado numa borda só: a assimetria é do desenho
            sangria += 1
            continue
        if abs(esq - dir_) > tol:
            fora += 1
            achados.append({"nivel": "importante", "regra": "Margens diferentes", "n": n, "rotulo": "",
                            "detalhe": f"o conteúdo começa a {esq} px da borda esquerda e termina a {dir_} px da direita (diferença de {abs(esq - dir_)} px)",
                            "sugestao": "abrir o bloco até a margem do outro lado ou centralizar; se a assimetria for de propósito, ignore"})
        else:
            iguais += 1
    ok.append(f"Margens iguais em {iguais} slide(s) (diferença até {tol} px)"
              + (f"; {sangria} slide(s) com sangria de um lado só ficaram fora da conta." if sangria else "."))


def relatorio(R, deck, achados, ok, estouro=None, folhas=None, marg=None):
    hoje = datetime.date.today().strftime("%d/%m/%Y")
    L = [f"# Revisão contra o design system · {R.get('deck', pathlib.Path(deck).stem)}", "",
         f"- **Data:** {hoje}", f"- **Deck:** `{deck}`", "- **Régua:** o DESIGN.md e o bloco de regras dele", ""]
    if marg is not None:
        margens(R, marg, achados, ok)
    if estouro is not None:
        for n, txt in estouro:
            achados.append({"nivel": "bloqueante", "regra": "Estouro na tela", "n": n, "rotulo": "", "detalhe": txt, "sugestao": "reduzir texto ou tamanho só nesse slide"})
        if not estouro:
            ok.append("Na tela (Chrome, 1920×1080): nenhum texto estoura, sai do slide ou fica cortado.")
    cont = collections.Counter(a["nivel"] for a in achados)
    L.append("**Resumo:** " + " · ".join(f"{cont.get(n, 0)} {n}" for n in NIVEIS))
    L.append("")
    for nivel in NIVEIS:
        itens = [a for a in achados if a["nivel"] == nivel]
        if not itens:
            continue
        L += [f"## {nivel.capitalize()} ({len(itens)})", ""]
        for a in sorted(itens, key=lambda x: (x["n"], x["regra"])):
            onde = f"Slide {a['n']}" + (f" ({a['rotulo']})" if a["rotulo"] else "") if a["n"] else "Deck"
            L.append(f"- **{onde} · {a['regra']}:** {a['detalhe']}" + (f" → {a['sugestao']}" if a["sugestao"] else ""))
        L.append("")
    L += ["## Já está certo", ""] + [f"- {x}" for x in ok] + [""]
    if folhas:
        L += ["## Fotos para o revisor visual", ""] + [f"- `{f}`" for f in folhas] + [""]
    return "\n".join(L), cont


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    design, deck = argv[1], argv[2]
    pasta = argv[argv.index("--tela") + 1] if "--tela" in argv else None
    saida = argv[argv.index("--relatorio") + 1] if "--relatorio" in argv else None
    R = regras(design)
    p, achados, ok = confere(R, deck)
    estouro = folhas = marg = None
    if pasta:
        estouro, folhas = tela(deck, pasta, len(p.slides))
        marg = getattr(tela, "margens", None)
    txt, cont = relatorio(R, deck, achados, ok, estouro, folhas, marg)
    if saida:
        pathlib.Path(saida).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(saida).write_text(txt, encoding="utf-8")
    else:
        print(txt)
    return cont


def resumo(design, deck, saida=None):
    """Para o gerador chamar depois de salvar: confere sem tela e devolve uma linha de resumo."""
    R = regras(design)
    p, achados, ok = confere(R, deck)
    txt, cont = relatorio(R, deck, achados, ok)
    if saida:
        pathlib.Path(saida).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(saida).write_text(txt, encoding="utf-8")
    return "Design system: " + " · ".join(f"{cont.get(n, 0)} {n}" for n in NIVEIS)


if __name__ == "__main__":
    main(sys.argv)
