#!/usr/bin/env python3
"""Documento A4 no padrão VMB: Markdown -> HTML (para a tela) e PDF A4 (para mandar), na mesma execução e com a mesma data.

Uso:
  documento.py <arquivo.md> [pasta de saída] [--nome NOME] [--dados calculo.py|dados.json]
      grava <NOME>.html e <NOME>.pdf (NOME = nome do .md, se não for dado). Sem pasta, grava ao lado do .md.
  documento.py --imprimir <página.html> <saída.pdf> [--paisagem]
      imprime em A4 uma página HTML que já existe (um painel, por exemplo), com o mesmo Chrome.

O Markdown começa com um cabeçalho simples (titulo, subtitulo, tipo, autor, publico, data...). Os recursos aceitos
estão no SKILL.md. Requer: markdown, PyMuPDF (fitz) e o Google Chrome (variável CHROME ou o caminho padrão do Mac).
Técnica de papel (A4, cabeçalho corrido, capítulo em página nova, sumário com página) vinda das apostilas internas da VMB.
"""
import argparse, base64, datetime, html, json, os, pathlib, re, runpy, shutil, subprocess, sys, tempfile, unicodedata

try:
    import markdown
    import fitz
except ImportError as e:
    raise SystemExit(f"Falta um pacote ({e.name}). Rode com o Python do kit: ~/.venvs/kit-vmb/bin/python")

SKILL = pathlib.Path(__file__).resolve().parent.parent
LOGO_PRETA = SKILL / "assets" / "logo-vmb-preta.png"
LOGO_BRANCA = SKILL / "assets" / "logo-vmb-branca.png"
MARGEM_MM = (24, 24, 20)          # topo, lados, base do @page. O confere_pdf.py usa os mesmos números.
EXT = ["tables", "sane_lists", "attr_list"]
CAMPOS = {"titulo", "subtitulo", "tipo", "autor", "area", "publico", "data", "capa", "sumario",
          "secao_em_pagina_nova", "rodape", "dados"}


def acha_chrome():
    for c in [os.environ.get("CHROME", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chromium-browser") or ""]:
        if c and os.path.exists(c):
            return c
    raise SystemExit("Não achei o Google Chrome. Instale o Chrome ou defina CHROME=/caminho/do/chrome")


# ---------- texto e números no formato brasileiro ----------

def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def norm(s):
    """Texto só com letras e números, minúsculo e sem acento: para achar o mesmo trecho no HTML e no PDF."""
    return re.sub(r"[^0-9a-z]", "", sem_acento(s).lower())


def chave(k):
    return re.sub(r"\W+", "_", sem_acento(k).strip().lower()).strip("_")


def sim(v):
    return sem_acento(str(v)).strip().lower() in ("sim", "s", "yes", "true", "1")


def numero_br(x, casas=0):
    s = f"{abs(x):,.{casas}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return ("-" if x < 0 else "") + s


def data_br(v):
    v = str(v).strip()
    for f in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return datetime.datetime.strptime(v, f).strftime("%d/%m/%Y")
        except ValueError:
            pass
    raise SystemExit(f"Data '{v}' não reconhecida. Use 31/12/2026.")


FORMATOS = {
    "brl": lambda x: ("-" if x < 0 else "") + "R$ " + numero_br(abs(x), 2),    # R$ 1.234,56 e -R$ 100,00
    "brl0": lambda x: ("-" if x < 0 else "") + "R$ " + numero_br(abs(x), 0),   # R$ 1.235
    "pct": lambda x: numero_br(x * 100, 1) + "%",        # 0,123 -> 12,3%
    "pct0": lambda x: numero_br(x * 100, 0) + "%",       # 0,123 -> 12%
    "num": lambda x: numero_br(x, 0),                    # 1.234
    "num1": lambda x: numero_br(x, 1),                   # 1.234,5
    "num2": lambda x: numero_br(x, 2),                   # 1.234,56
    "data": data_br,                                     # 2026-12-31 -> 31/12/2026
}


def carrega_dados(arq):
    """Os números do documento vêm de um lugar só: um calculo.py (com o dicionário DADOS) ou um .json."""
    if not arq.exists():
        raise SystemExit(f"Não achei o arquivo de dados: {arq}")
    if arq.suffix.lower() == ".py":
        d = runpy.run_path(str(arq)).get("DADOS")
        if not isinstance(d, dict):
            raise SystemExit(f"{arq.name} precisa ter um dicionário DADOS = {{...}}")
        return d
    return json.loads(arq.read_text(encoding="utf-8"))


def aplica_dados(texto, dados):
    faltam = []

    def troca(m):
        k, f = m.group(1), (m.group(2) or "").lower()
        if k not in dados:
            faltam.append(k)
            return m.group(0)
        v = dados[k]
        if f:
            if f not in FORMATOS:
                raise SystemExit(f"Formato '{f}' não existe em {{{{{k}|{f}}}}}. Use: {', '.join(FORMATOS)}")
            return FORMATOS[f](v)
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return str(v)
        return numero_br(v, 0) if float(v).is_integer() else numero_br(v, 2)

    t = re.sub(r"\{\{\s*([A-Za-z_][\w]*)\s*(?:\|\s*(\w+)\s*)?\}\}", troca, texto)
    if faltam:
        raise SystemExit("Faltam nos dados: " + ", ".join(sorted(set(faltam))))
    return t


# ---------- leitura do Markdown ----------

def le_documento(arq):
    t = arq.read_text(encoding="utf-8").replace("\r\n", "\n").lstrip("\ufeff")
    meta = {}
    m = re.match(r"---\n(.*?)\n---[ \t]*(?:\n|$)", t, re.S)
    if m:
        for linha in m.group(1).splitlines():
            if not linha.strip() or linha.lstrip().startswith("#"):
                continue
            if ":" not in linha:
                raise SystemExit(f"Cabeçalho do documento: a linha '{linha}' precisa ser 'chave: valor'")
            k, v = linha.split(":", 1)
            meta[chave(k)] = v.strip().strip('"').strip("'")
        t = t[m.end():]
    desconhecidos = sorted(set(meta) - CAMPOS)
    if desconhecidos:
        print("aviso: campos do cabeçalho que não uso:", ", ".join(desconhecidos))
    if not meta.get("titulo"):
        raise SystemExit("O cabeçalho precisa de 'titulo:'. Veja o exemplo/exemplo.md da skill.")
    return meta, t


def inline(s):
    h = markdown.markdown(s, extensions=EXT).strip()
    return re.sub(r"^<p>(.*)</p>$", r"\1", h, flags=re.S)


ITEM = re.compile(r"^([ \t]*)([-*+]|\d+[.)])[ \t]+")


def arruma_listas(md):
    """O pacote markdown só vê a lista com linha em branco antes e sublista com 4 espaços. Quem escreve quase nunca faz
    assim: põe a linha em branco que falta e leva a sublista de 2 ou 3 espaços para 4."""
    saida, ant = [], ""
    for linha in md.split("\n"):
        m = ITEM.match(linha)
        if m:
            ind = len(m.group(1).expandtabs(4))
            if ind % 4:
                linha = " " * (4 * (ind // 4 + 1)) + linha.lstrip()
            if ant.strip() and not ITEM.match(ant) and not ant.lstrip().startswith(("|", ">")) and not ant.startswith("    "):
                saida.append("")
        saida.append(linha)
        ant = linha
    return "\n".join(saida)


BLOCO = re.compile(r"^>[ \t]?\[!(recado|nota|premissas)\][ \t]*(.*)\n((?:>.*(?:\n|$))*)", re.M | re.I)


def corpo_html(md, base):
    """Markdown do corpo -> HTML, com os recursos da casa (caixas, quebra, destaque, fonte, imagem embutida)."""
    guardados = []

    def destaque(s):                                       # ==assim== vira texto em ciano escuro
        return re.sub(r"(?<![=\w])==(?=\S)([^=\n]+?)(?<=\S)==(?![=\w])", r'<span class="destaque">\1</span>', s)

    def caixa(m):
        tipo, titulo = m.group(1).lower(), m.group(2).strip()
        dentro = re.sub(r"^>[ \t]?", "", m.group(3), flags=re.M)
        if tipo == "premissas" and not titulo:
            titulo = "Premissas desta conta"
        rt = f'<p class="rt">{inline(destaque(titulo))}</p>' if titulo else ""
        guardados.append(f'<div class="caixa {tipo}">{rt}{markdown.markdown(destaque(arruma_listas(dentro)), extensions=EXT)}</div>')
        return f"\n\n@@BLOCO{len(guardados) - 1}@@\n\n"

    md = BLOCO.sub(caixa, md)
    md = re.sub(r"^[ \t]*\[\[\s*quebra\s*\]\][ \t]*$", "\n\n@@QUEBRA@@\n\n", md, flags=re.M | re.I)
    h = markdown.markdown(destaque(arruma_listas(md)), extensions=EXT)
    h = re.sub(r"<p>@@BLOCO(\d+)@@</p>", lambda m: guardados[int(m.group(1))], h)
    h = h.replace("<p>@@QUEBRA@@</p>", '<div class="quebra" data-pagina-nova></div>')
    h = re.sub(r"<p>(Fontes?:)\s*", r'<p class="fonte"><span>\1</span> ', h)
    h = h.replace("<table>", '<div class="tabela"><table>').replace("</table>", "</table></div>")

    def figura(m):
        img = m.group(1)
        alt = re.search(r'alt="([^"]*)"', img)
        leg = f"<figcaption>{alt.group(1)}</figcaption>" if alt and alt.group(1).strip() else ""
        return f"<figure>{img}{leg}</figure>"

    h = re.sub(r"<p>\s*(<img [^>]*>)\s*</p>", figura, h)

    def embute(src):
        src = html.unescape(src)
        if re.match(r"(https?:|data:)", src):
            return f'src="{html.escape(src, quote=True)}"'
        arq = (base / src).resolve()
        if not arq.exists():
            raise SystemExit(f"Imagem não encontrada: {src} (procurei em {arq})")
        tipo = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml",
                ".webp": "image/webp", ".gif": "image/gif"}.get(arq.suffix.lower())
        if not tipo:
            raise SystemExit(f"Formato de imagem não aceito: {arq.name} (use PNG, JPG, SVG ou WEBP)")
        return f'src="data:{tipo};base64,{base64.b64encode(arq.read_bytes()).decode()}"'

    h = re.sub(r'<img ([^>]*?)src="([^"]+)"', lambda m: "<img " + m.group(1) + embute(m.group(2)), h)
    return h


def titulos(h, nova_pagina):
    """Seções (##) com id, número em ciano e, quando pedido, página nova. '#' no corpo também vira seção."""
    if re.search(r"<h1[\s>]", h):
        h = re.sub(r"<(/?)h([1-5])([\s>])", lambda m: f"<{m.group(1)}h{int(m.group(2)) + 1}{m.group(3)}", h)
    secoes = []

    def h2(m):
        attrs, txt = m.group(1), m.group(2)
        n = len(secoes) + 1
        txt = re.sub(r"^(\d+(?:\.\d+)*)\.?\s+", r'<span class="num">\1</span>', txt)
        limpo = re.sub(r"<[^>]+>", " ", txt)
        sid = re.search(r'id="([^"]+)"', attrs)
        sid = sid.group(1) if sid else f"s{n}"
        attrs = re.sub(r'\s*id="[^"]*"', "", attrs)
        classe = ' class="pagina-nova" data-pagina-nova' if nova_pagina else ""
        secoes.append((sid, txt, limpo))
        return f'<h2 id="{sid}"{attrs}{classe}>{txt}</h2>'

    h = re.sub(r"<h2([^>]*)>(.*?)</h2>", h2, h, flags=re.S)
    return h, secoes


# ---------- montagem ----------

def logo_recortado(arq):
    """O PNG do logo tem muita borda transparente: recorta na marca e devolve em base64."""
    pix = fitz.Pixmap(str(arq))
    if not pix.alpha:
        return base64.b64encode(arq.read_bytes()).decode()
    w, h, n, s, st = pix.width, pix.height, pix.n, pix.samples, pix.stride
    linhas = [y for y in range(h) if max(s[y * st + n - 1:y * st + w * n:n]) > 16]
    colunas = [x for x in range(w) if max(s[x * n + n - 1::st]) > 16]
    r = fitz.IRect(colunas[0], linhas[0], colunas[-1] + 1, linhas[-1] + 1)
    out = fitz.Pixmap(pix.colorspace, r, True)
    out.copy(pix, r)
    return base64.b64encode(out.tobytes("png")).decode()


def css_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def _traco(x0, x1, base, topo=-2, incl=0.27):
    """Paralelogramo inclinado como o traço ciano do V do logo, em mm da página A4."""
    d = (base - topo) * incl
    return f"{x0},{base} {x1},{base} {x1 + d:.1f},{topo} {x0 + d:.1f},{topo}"


TRACO = ('<svg class="traco" viewBox="0 0 210 297" preserveAspectRatio="none" aria-hidden="true"><defs>'
         '<linearGradient id="tg1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#12B6D3" stop-opacity=".95"/>'
         '<stop offset=".75" stop-color="#12B6D3" stop-opacity=".2"/><stop offset="1" stop-color="#12B6D3" stop-opacity="0"/></linearGradient>'
         '</defs>'
         f'<polygon points="{_traco(168, 176, 142)}" fill="url(#tg1)"/>'
         f'<polygon points="{_traco(183, 183.7, 112)}" fill="#12B6D3" fill-opacity=".55"/></svg>')

CSS = """
:root {
  --fundo: #FFFFFF; --fundo-2: #F7F9FA; --tinta: #16232F; --texto: #33424E; --apoio: #6B7A86; --linha: #DCE3E8;
  --ciano: #12B6D3; --ciano-esc: #077A8E; --ciano-cl: #E3F6FA; --escuro: #111A21;
  --f-tit: "Montserrat", "Avenir Next", "Helvetica Neue", Arial, sans-serif;
  --f-txt: "Inter", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  color-scheme: light;
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--fundo); color: var(--texto); font: 400 17px/1.65 var(--f-txt); }
.folha { max-width: 39rem; margin: 0 auto; padding: 0 16px 4rem; }
a { color: var(--ciano-esc); text-underline-offset: 2px; }
a:focus-visible { outline: 2px solid var(--ciano); outline-offset: 2px; }

/* tela: barra do topo e abertura (a capa do papel está no @media print) */
.topo { display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: 1.4rem 0 1.1rem; border-bottom: 1px solid var(--linha); }
.topo img { display: block; height: 24px; width: auto; }
.topo span { font-size: .8rem; color: var(--apoio); text-align: right; }
.capa { padding: 2.8rem 0 2.2rem; }
.capa .logo, .capa .traco, .capa .aviso { display: none; }
.capa .rotulo { font: 600 .95rem/1.3 var(--f-tit); color: var(--ciano-esc); margin: 0 0 .7rem; }
.capa h1 { font: 600 clamp(2rem, 6vw, 2.5rem)/1.12 var(--f-tit); color: var(--tinta); margin: 0; text-wrap: balance; }
.capa .regua { width: 56px; height: 4px; background: var(--ciano); margin: 1.4rem 0 1rem; }
.capa .sub { font-size: 1.15rem; line-height: 1.5; margin: 0; }
.capa dl { display: grid; grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr)); gap: .8rem 1.5rem; margin: 2rem 0 0; padding-top: 1rem; border-top: 1px solid var(--linha); }
.capa dt { font-size: .78rem; color: var(--apoio); margin-bottom: .1rem; }
.capa dd { margin: 0; font-size: .95rem; font-weight: 600; color: var(--tinta); }

/* sumário */
.sumario { margin: 0 0 2.6rem; }
.sumario-t { font: 600 1.1rem/1.3 var(--f-tit); color: var(--tinta); margin: 0 0 .5rem; }
.sumario ol { list-style: none; margin: 0; padding: 0; border-top: 1px solid var(--linha); }
.sumario li { border-bottom: 1px solid var(--linha); }
.sumario a { display: flex; gap: 1rem; align-items: baseline; padding: .55rem 0; color: var(--tinta); text-decoration: none; font-weight: 500; }
.sumario a:hover { color: var(--ciano-esc); }
.sumario .t { flex: 1; min-width: 0; }
.sumario .num, .corpo h2 .num { color: var(--ciano-esc); margin-right: .55rem; font-variant-numeric: tabular-nums; }
.sumario .pg { display: none; color: var(--apoio); font-variant-numeric: tabular-nums; }

/* corpo */
.corpo h2 { font: 600 1.5rem/1.22 var(--f-tit); color: var(--tinta); margin: 2.8rem 0 .9rem; padding-top: 1.1rem; border-top: 1px solid var(--linha); text-wrap: balance; }
.corpo > h2:first-child { margin-top: 0; padding-top: 0; border-top: 0; }
.corpo h3 { font: 600 1.12rem/1.3 var(--f-tit); color: var(--tinta); margin: 2rem 0 .5rem; }
.corpo h4 { font: 600 1rem/1.4 var(--f-txt); color: var(--tinta); margin: 1.5rem 0 .4rem; }
.corpo p { margin: 0 0 .95rem; }
.corpo ul, .corpo ol { margin: 0 0 1rem; padding-left: 1.35rem; }
.corpo li { margin-bottom: .4rem; padding-left: .15rem; }
.corpo li::marker { color: var(--ciano-esc); }
.corpo li > p { margin-bottom: .4rem; }
.corpo strong { font-weight: 600; color: var(--tinta); }
.destaque { color: var(--ciano-esc); font-weight: 600; }
.corpo hr { border: 0; border-top: 1px solid var(--linha); margin: 2rem 0; }
.corpo blockquote { margin: 1.6rem 0; padding: .15rem 0 .15rem 1.2rem; border-left: 4px solid var(--ciano); font: 500 1.12rem/1.5 var(--f-tit); color: var(--tinta); }
.corpo blockquote p { margin: .3rem 0; }
.caixa { margin: 1.5rem 0; padding: 1rem 1.25rem 1.05rem; border-left: 4px solid var(--ciano); }
.caixa.recado { background: var(--ciano-cl); }
.caixa.nota { border: 1px solid var(--linha); border-left: 4px solid var(--tinta); }
.caixa.premissas { border: 1px solid var(--linha); border-left: 4px solid var(--ciano); }
.caixa .rt { font: 600 1rem/1.35 var(--f-tit); color: var(--tinta); margin: 0 0 .45rem; }
.caixa > :last-child, .caixa li:last-child { margin-bottom: 0; }
.tabela { margin: 1.3rem 0 1.5rem; overflow-x: auto; }
.corpo table { border-collapse: collapse; width: 100%; font-size: .9rem; line-height: 1.45; font-variant-numeric: tabular-nums; }
.corpo th { font-weight: 600; color: var(--tinta); text-align: left; vertical-align: bottom; padding: .5rem .9rem .5rem 0; border-bottom: 1.5px solid var(--tinta); }
.corpo td { vertical-align: top; padding: .5rem .9rem .5rem 0; border-bottom: 1px solid var(--linha); }
.corpo th:last-child, .corpo td:last-child { padding-right: 0; }
.fonte { font-size: .8rem; line-height: 1.45; color: var(--apoio); }
.fonte span { font-weight: 600; }
figure { margin: 1.6rem 0; }
figure img { display: block; max-width: 100%; height: auto; margin: 0 auto; }
figcaption { font-size: .8rem; line-height: 1.45; color: var(--apoio); margin-top: .6rem; }
code { font-family: ui-monospace, Menlo, monospace; font-size: .88em; background: var(--fundo-2); padding: .1em .3em; }
.quebra { display: none; }
.fim { margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--linha); font-size: .8rem; color: var(--apoio); }

/* papel: A4, sempre claro, capa sem margem, cabeçalho corrido e número de página nas margens */
@media print {
  @page { size: A4; margin: __M_TOPO__mm __M_LADO__mm __M_BASE__mm;
    @top-left { content: __TITULO__; font: 600 7.5pt "Montserrat", "Helvetica Neue", Arial, sans-serif; color: #6B7A86; vertical-align: bottom; padding-bottom: 2.6mm; margin-bottom: 6mm; border-bottom: .5pt solid #DCE3E8; }
    @top-right { content: __TOPO__; font: 400 7.5pt "Inter", "Helvetica Neue", Arial, sans-serif; color: #6B7A86; vertical-align: bottom; padding-bottom: 2.6mm; margin-bottom: 6mm; border-bottom: .5pt solid #DCE3E8; }
    @bottom-left { content: __RODAPE__; font: 400 7.5pt "Inter", "Helvetica Neue", Arial, sans-serif; color: #6B7A86; vertical-align: top; padding-top: 4.5mm; }
    @bottom-right { content: counter(page) " de " counter(pages); font: 500 7.5pt "Inter", "Helvetica Neue", Arial, sans-serif; color: #6B7A86; vertical-align: top; padding-top: 4.5mm; } }
  @page capa { margin: 0; @top-left { content: none; border: 0; } @top-right { content: none; border: 0; } @bottom-left { content: none; } @bottom-right { content: none; } }
  html, body { background: #FFFFFF; }
  body { font-size: 10.4pt; line-height: 1.52; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .folha { max-width: none; padding: 0; }
  .topo, .fim { display: none; }
  p, li { orphans: 3; widows: 3; }
  .corpo p:has(+ .tabela), .corpo p:has(+ figure) { break-after: avoid; }   /* a frase que apresenta a tabela vai junto */
  a { color: inherit; text-decoration: none; }

  .capa { page: capa; position: relative; overflow: hidden; height: 296mm; padding: 26mm 24mm 20mm; display: flex; flex-direction: column; break-after: page; }
  .capa .logo-preta { display: block; width: 44mm; height: auto; position: relative; }
  .capa .traco { display: block; position: absolute; left: 0; top: 0; width: 210mm; height: 296mm; }
  .capa .titulo { margin-top: auto; position: relative; }
  .capa .rotulo { font-size: 11pt; margin-bottom: 5mm; }
  .capa h1 { font-size: 30pt; line-height: 1.12; max-width: 150mm; }
  .capa .regua { width: 18mm; height: 1.2mm; margin: 9mm 0 6mm; }
  .capa .sub { font-size: 13pt; line-height: 1.45; max-width: 140mm; }
  .capa dl { position: relative; margin-top: 30mm; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6mm; padding-top: 5mm; border-top: .3mm solid #DCE3E8; }
  .capa dt { font-size: 7.5pt; margin-bottom: 1.2mm; }
  .capa dd { font-size: 9.5pt; }
  .capa .aviso { display: block; position: relative; margin: 6mm 0 0; font-size: 7.5pt; line-height: 1.45; color: #6B7A86; }
  .capa.escura { background: #111A21; height: 297mm; margin-bottom: -1mm; }   /* pinta a folha toda; no fluxo ocupa 296 mm e não cria página em branco */
  .capa.escura .logo-preta { display: none; }
  .capa.escura .logo-branca { display: block; width: 44mm; height: auto; position: relative; }
  .capa.escura .rotulo { color: #12B6D3; }
  .capa.escura h1, .capa.escura dd { color: #FFFFFF; }
  .capa.escura .sub { color: #C9D4DA; }
  .capa.escura dl { border-top-color: #2A3944; }
  .capa.escura dt, .capa.escura .aviso { color: #9FB0BA; }
  /* capa compacta (comunicado curto): o título abre a 1ª página, sem página só de capa */
  .capa.compacta { page: auto; height: auto; overflow: visible; padding: 0 0 7mm; margin-bottom: 7mm; break-after: auto; border-bottom: .3mm solid #DCE3E8; }
  .capa.compacta .traco, .capa.compacta .aviso { display: none; }
  .capa.compacta .logo-preta { width: 34mm; }
  .capa.compacta .titulo { margin-top: 9mm; }
  .capa.compacta .rotulo { font-size: 9.5pt; margin-bottom: 3mm; }
  .capa.compacta h1 { font-size: 21pt; }
  .capa.compacta .regua { margin: 5mm 0 4mm; }
  .capa.compacta .sub { font-size: 11pt; }
  .capa.compacta dl { margin-top: 7mm; padding-top: 3.5mm; }

  .sumario { margin-bottom: 9mm; }
  .sumario-t { font-size: 15pt; margin-bottom: 4mm; }
  .sumario a { padding: 2.3mm 0; }
  .sumario .pg { display: inline; }

  .corpo h2 { font-size: 15pt; margin: 10mm 0 3.5mm; padding-top: 0; border-top: 0; break-after: avoid; }   /* sem filete: no topo da página ele dobrava com a linha do cabeçalho */
  .corpo .quebra + h2 { margin-top: 0; }
  .corpo h2.pagina-nova { break-before: page; margin-top: 0; padding-top: 5mm; border-top: 1.1mm solid #12B6D3; font-size: 19pt; margin-bottom: 5mm; }
  .corpo h3 { font-size: 11.5pt; margin: 6mm 0 2mm; break-after: avoid; }
  .corpo h4 { font-size: 10.4pt; margin: 4.5mm 0 1.5mm; break-after: avoid; }
  .corpo p { margin-bottom: 2.8mm; }
  .corpo ul, .corpo ol { margin-bottom: 3.2mm; }
  .corpo li { margin-bottom: 1.3mm; }
  .corpo blockquote { font-size: 11.5pt; margin: 6mm 0; break-inside: avoid; }
  .caixa { margin: 5mm 0; padding: 3.8mm 5mm 4mm; break-inside: avoid; }
  .caixa .rt { font-size: 10.5pt; }
  .tabela { overflow: visible; margin: 4mm 0 5mm; break-inside: avoid; }   /* tabela curta não se divide; a longa divide e repete o cabeçalho */
  .corpo table { font-size: 9pt; }
  .corpo thead { display: table-header-group; }
  .corpo tr { break-inside: avoid; }
  figure { margin: 5mm 0; break-inside: avoid; }
  figure img { max-height: 115mm; }
  figcaption { font-size: 8pt; margin-top: 2mm; }
  .fonte { font-size: 8pt; }
  .quebra { display: block; break-before: page; height: 0; margin: 0; }
  .quebra + .quebra { display: none; }
  .corpo .quebra + h2.pagina-nova { break-before: auto; }   /* [[quebra]] antes de seção que já abre página: uma quebra só, sem página em branco */
}
"""


def montar(meta, corpo, secoes, data, gerado, paginas=None):
    titulo, tipo = meta["titulo"], meta.get("tipo", "")
    autor = meta.get("autor") or meta.get("area", "")
    rodape = meta.get("rodape") or "VMB Invest"
    e = html.escape
    preta, branca = logo_recortado(LOGO_PRETA), logo_recortado(LOGO_BRANCA)
    itens = [("Feito por", autor), ("Para", meta.get("publico", "")), ("Data", data)]
    dl = "".join(f"<div><dt>{a}</dt><dd>{e(b)}</dd></div>" for a, b in itens if b)
    tipo_capa = sem_acento(meta.get("capa", "")).lower().strip()
    # capa: escura (página inteira escura) · compacta, nao ou sem (título no alto da 1ª página, para comunicado curto)
    escura = " escura" if tipo_capa.startswith("escur") else (" compacta" if tipo_capa.startswith(("compact", "nao", "sem")) else "")
    rotulo = f'<p class="rotulo">{e(tipo)}</p>' if tipo else ""
    sub = f'<p class="sub">{e(meta["subtitulo"])}</p>' if meta.get("subtitulo") else ""
    capa = (f'<header class="capa{escura}">{TRACO}'
            f'<img class="logo logo-preta" src="data:image/png;base64,{preta}" alt="VMB Invest">'
            f'<img class="logo logo-branca" src="data:image/png;base64,{branca}" alt="">'
            f'<div class="titulo">{rotulo}<h1>{e(titulo)}</h1><div class="regua"></div>{sub}</div>'
            f'<dl>{dl}</dl><p class="aviso">{e(rodape)}</p></header>')
    sumario = ""
    if sim(meta.get("sumario", "")) and secoes:
        pg = paginas or {}
        itens_s = "".join(f'<li><a href="#{sid}"><span class="t">{txt}</span><span class="pg">{pg.get(sid, "")}</span></a></li>'
                          for sid, txt, _ in secoes)
        sumario = f'<nav class="sumario" aria-label="Sumário"><p class="sumario-t">Sumário</p><ol>{itens_s}</ol></nav>'
    topo_dir = f"{tipo} · {data}" if tipo else data
    css = (CSS.replace("__TITULO__", css_str(titulo)).replace("__TOPO__", css_str(topo_dir)).replace("__RODAPE__", css_str(rodape))
           .replace("__M_TOPO__", str(MARGEM_MM[0])).replace("__M_LADO__", str(MARGEM_MM[1])).replace("__M_BASE__", str(MARGEM_MM[2])))
    return ('<!doctype html>\n<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{e(titulo)}</title>\n'
            f'<meta name="vmb:data" content="{data}">\n<meta name="vmb:gerado" content="{gerado}">\n'
            '<meta name="vmb:gerador" content="documento-pdf-vmb">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:wght@500;600;700&display=swap">\n'
            f"<style>{css}</style>\n</head>\n<body>\n<div class=\"folha\">\n"
            f'<div class="topo"><img src="data:image/png;base64,{preta}" alt="VMB Invest"><span>{e(topo_dir)}</span></div>\n'
            f"{capa}\n{sumario}\n<main class=\"corpo\">\n{corpo}\n</main>\n"
            f'<footer class="fim">{e(rodape)} · versão de {data}</footer>\n</div>\n</body>\n</html>\n')


# ---------- impressão ----------

def imprimir(texto_html, pdf_destino):
    """Imprime o HTML em PDF com o Chrome sem janela. Copia para uma pasta temporária de nome simples (caminho com acento
    e espaço falha) e usa um perfil próprio (com outro Chrome aberto, o perfil comum travava a impressão)."""
    chrome = acha_chrome()
    with tempfile.TemporaryDirectory() as tmp:
        o, d = pathlib.Path(tmp) / "doc.html", pathlib.Path(tmp) / "doc.pdf"
        o.write_text(texto_html, encoding="utf-8")
        r = subprocess.run([chrome, "--headless", "--disable-gpu", "--no-sandbox", "--use-mock-keychain", f"--user-data-dir={tmp}/perfil",
                            "--no-first-run", "--no-default-browser-check", "--virtual-time-budget=30000",
                            "--run-all-compositor-stages-before-draw", "--no-pdf-header-footer",
                            f"--print-to-pdf={d}", o.as_uri()], capture_output=True, text=True, timeout=240)
        if not d.exists() or d.stat().st_size == 0:
            raise SystemExit("O Chrome não gerou o PDF.\n" + (r.stderr or "")[-1500:])
        pathlib.Path(pdf_destino).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(d, pdf_destino)


def paginas_das_secoes(pdf, secoes):
    """Acha a página de cada seção no PDF pelas linhas de letra grande (o sumário tem letra pequena e não confunde)."""
    doc = fitz.open(str(pdf))
    grandes = []
    for i, pg in enumerate(doc):
        if i == 0:
            continue
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                sp = [s for s in l["spans"] if s["text"].strip()]
                if sp and max(s["size"] for s in sp) >= 13:
                    grandes.append((i + 1, norm("".join(s["text"] for s in sp))))
    achou, k = {}, 0
    for sid, _, limpo in secoes:
        alvo = norm(limpo)
        for j in range(k, len(grandes)):
            t = grandes[j][1]
            if len(t) >= 4 and (alvo.startswith(t) or t.startswith(alvo)):
                achou[sid], k = grandes[j][0], j + 1
                break
    return achou


def carimba(pdf, meta, data, gerado):
    """Grava no PDF a mesma data e o mesmo carimbo de geração do HTML (o confere_pdf.py compara os dois)."""
    doc = fitz.open(str(pdf))
    doc.set_metadata({"title": meta["titulo"], "author": meta.get("autor") or meta.get("area") or "VMB Invest",
                      "subject": meta.get("subtitulo", ""), "keywords": f"vmb:data={data}; vmb:gerado={gerado}",
                      "creator": "documento-pdf-vmb", "producer": "VMB Invest"})
    tmp = pathlib.Path(str(pdf) + ".tmp")
    doc.save(str(tmp), garbage=3, deflate=True)
    doc.close()
    os.replace(tmp, pdf)
    return fitz.open(str(pdf)).page_count


def gerar(md_arq, saida, nome=None, dados_arq=None):
    md_arq = pathlib.Path(md_arq).resolve()
    meta, corpo_md = le_documento(md_arq)
    dados_arq = dados_arq or meta.get("dados")
    if dados_arq:
        p = pathlib.Path(dados_arq)
        dados = carrega_dados(p if p.is_absolute() else (md_arq.parent / p))
        meta = {k: aplica_dados(v, dados) for k, v in meta.items()}
        corpo_md = aplica_dados(corpo_md, dados)
    elif re.search(r"\{\{\s*\w+", corpo_md):
        raise SystemExit("O texto tem {{...}} mas não há arquivo de dados (use 'dados: calculo.py' no cabeçalho ou --dados)")
    data = data_br(meta["data"]) if meta.get("data") else datetime.date.today().strftime("%d/%m/%Y")
    gerado = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    corpo, secoes = titulos(corpo_html(corpo_md, md_arq.parent), sim(meta.get("secao_em_pagina_nova", "")))
    saida = pathlib.Path(saida).resolve() if saida else md_arq.parent
    saida.mkdir(parents=True, exist_ok=True)
    nome = nome or md_arq.stem
    h_out, p_out = saida / f"{nome}.html", saida / f"{nome}.pdf"
    paginas = None
    if sim(meta.get("sumario", "")) and secoes:          # 1ª passada só para achar a página de cada seção
        imprimir(montar(meta, corpo, secoes, data, gerado), p_out)
        paginas = paginas_das_secoes(p_out, secoes)
    texto = montar(meta, corpo, secoes, data, gerado, paginas)
    h_out.write_text(texto, encoding="utf-8")            # o PDF sai deste mesmo HTML, na mesma execução
    imprimir(texto, p_out)
    n = carimba(p_out, meta, data, gerado)
    print(f"{h_out.name} ({h_out.stat().st_size // 1024} KB) e {p_out.name} ({n} páginas, {p_out.stat().st_size // 1024} KB) · data {data}")
    print(f"pasta: {saida}")
    if paginas is not None and len(paginas) < len(secoes):
        print("aviso: não achei no PDF a página de", [l for s, _, l in secoes if s not in paginas])
    print("Agora confira: confere_pdf.py", p_out.name)
    return h_out, p_out


def imprimir_pagina(entrada, destino, paisagem=False):
    """Imprime uma página HTML que já existe (um painel, por exemplo). Os caminhos relativos continuam valendo."""
    entrada = pathlib.Path(entrada).resolve()
    t = entrada.read_text(encoding="utf-8")
    extra = (f'<base href="{entrada.parent.as_uri()}/">'
             f'<style>@page {{ size: A4{" landscape" if paisagem else ""}; margin: 10mm; }} '
             'html, body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }</style>')
    t = re.sub(r"(<head[^>]*>)", lambda m: m.group(1) + extra, t, count=1, flags=re.I) if re.search(r"<head[^>]*>", t, re.I) else extra + t
    imprimir(t, destino)
    print(f"{pathlib.Path(destino).name}: {fitz.open(str(destino)).page_count} páginas")


def main():
    ap = argparse.ArgumentParser(description="Markdown -> HTML e PDF A4 no padrão VMB")
    ap.add_argument("entrada", nargs="?", help="arquivo .md")
    ap.add_argument("saida", nargs="?", help="pasta de saída (padrão: a pasta do .md)")
    ap.add_argument("--nome", help="nome dos arquivos de saída, sem extensão")
    ap.add_argument("--dados", help="calculo.py (com DADOS = {...}) ou dados.json")
    ap.add_argument("--imprimir", nargs=2, metavar=("PAGINA_HTML", "SAIDA_PDF"), help="imprime em A4 um HTML que já existe")
    ap.add_argument("--paisagem", action="store_true", help="com --imprimir: A4 deitado")
    a = ap.parse_args()
    if a.imprimir:
        imprimir_pagina(a.imprimir[0], a.imprimir[1], a.paisagem)
    elif a.entrada:
        gerar(a.entrada, a.saida, a.nome, a.dados)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
