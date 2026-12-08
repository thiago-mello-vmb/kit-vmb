#!/usr/bin/env python3
"""Confere um documento do documento.py antes de entregar.

Uso:
  confere_pdf.py <arquivo.pdf> [--html arquivo.html] [--proibido "nome real" ...] [--limite 0.25]
                 [--fotos pasta] [--sem-fotos] [--sem-tela]

O que confere:
  - quantas páginas e quanto de cada página ficou em branco embaixo (sobra acima do limite = corrigir);
  - se o HTML e o PDF têm a mesma data e saíram da mesma execução, e se toda seção do HTML está no PDF;
  - termos proibidos na VMB ("closer", "CRM", "blindagem patrimonial") e travessão (—) como pontuação;
  - os termos passados com --proibido (o nome real de um cliente, para provar a anonimização);
  - avisos: número fora do formato brasileiro, palavra com cara de IA, conta sem "Premissas desta conta".
Gera a foto de cada página (pagina-01.png...), a visão geral (visao-geral.png) e a foto do HTML na tela
(tela-1280.png e tela-390.png). Olhe as fotos: o arquivo certo não garante a página bonita.
Sai com código 1 se houver algo a corrigir.
"""
import argparse, html, os, pathlib, re, shutil, subprocess, sys, tempfile, unicodedata

try:
    import fitz
except ImportError:
    raise SystemExit("Falta o PyMuPDF (fitz). Rode com o Python do kit: ~/.venvs/kit-vmb/bin/python")

MM = 72 / 25.4
TOPO_MM, BASE_MM = 24, 20            # as margens do @page do documento.py (cabeçalho e rodapé ficam fora da medida)

PROIBIDOS = [(r"\bclosers?\b", 'use "especialista", nunca "closer"'),
             (r"\bcrm\b", 'use "Sistema VMB", nunca "CRM"'),
             (r"\bblindagem\s+patrimonial\b", 'nunca "blindagem patrimonial"')]
UFS = "(?:ac|al|ap|am|ba|ce|df|es|go|ma|mt|ms|mg|pa|pb|pr|pe|pi|rj|rn|rs|ro|rr|sc|sp|se|to)"   # CRM-RJ é o registro do médico
CARA_DE_IA = [r"\brobust[oa]s?\b", r"\balavanc\w*", r"\bmergulh\w*", r"\bpotencializ\w*", r"\bcrucia(?:l|is)\b",
              r"\bvale ressaltar\b", r"\bnao e apenas\b"]
FORMATO = [(r"R\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?(?!\d)", "valor no formato americano (use R$ 1.234,56)"),
           (r"R\$\d", 'falta o espaço depois de "R$" (use R$ 1.234,56)'),
           (r"(?<![\d.,])\d+\.\d+\s?%", "porcentagem com ponto (use 12,3%)"),
           (r"\b\d{4}-\d{2}-\d{2}\b", "data no formato 2026-12-31 (use 31/12/2026)")]


def acha_chrome():
    for c in [os.environ.get("CHROME", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chromium-browser") or ""]:
        if c and os.path.exists(c):
            return c
    return None


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def simples(s):
    """Minúsculo, sem acento e com os espaços juntados: para buscar palavra inteira."""
    return re.sub(r"\s+", " ", sem_acento(s).lower())


def norm(s):
    return re.sub(r"[^0-9a-z]", "", sem_acento(s).lower())


def trecho(texto, ini, fim, larg=35):
    return "..." + texto[max(0, ini - larg):fim + larg].replace("\n", " ").strip() + "..."


def texto_do_html(h):
    """O que se lê no HTML: texto visível mais alt, title e metas (onde um nome também pode escapar)."""
    h = re.sub(r"<(style|script)\b.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"data:[^\"')\s]+", " ", h)
    attrs = " ".join(re.findall(r'(?:alt|title|content|aria-label)="([^"]*)"', h))
    corpo = re.sub(r"<[^>]+>", " ", h)
    return html.unescape(corpo + "\n" + attrs)


def meta_html(h, nome):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % re.escape(nome), h)
    return m.group(1) if m else None


def sobra(pg):
    """Fração da área de texto que ficou em branco embaixo (0 = cheia; 1 = vazia)."""
    z = 0.5
    pix = pg.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csGRAY, alpha=False)
    w, st, s = pix.width, pix.stride, pix.samples
    y0 = int(TOPO_MM * MM * z) + 2
    y1 = int((pg.rect.height - BASE_MM * MM) * z) - 2
    for y in range(y1, y0, -1):
        if min(s[y * st:y * st + w]) < 200:
            return (y1 - y) / (y1 - y0)
    return 1.0


def inicio_da_pagina(pg):
    y0, y1 = TOPO_MM * MM - 2, pg.rect.height - BASE_MM * MM + 2
    blocos = sorted((b for b in pg.get_text("blocks") if b[1] >= y0 and b[3] <= y1 and b[4].strip()),
                    key=lambda b: (round(b[1]), b[0]))
    return norm(" ".join(b[4] for b in blocos[:3]))


def quebras_do_html(h):
    """Textos que abrem página nova de propósito (seção em página nova, apêndice, [[quebra]])."""
    h = re.sub(r"<(style|script)\b.*?</\1>", " ", h, flags=re.S | re.I)
    saida = []
    for m in re.finditer(r"data-pagina-nova", h):
        resto = h[m.end():m.end() + 4000]
        resto = resto[resto.find(">") + 1:]
        t = norm(html.unescape(re.sub(r"<[^>]+>", " ", resto)))[:18]
        if t:
            saida.append(t)
    return saida


def fotos(doc, pasta, marcas):
    pasta.mkdir(parents=True, exist_ok=True)
    for velho in list(pasta.glob("pagina-*.png")) + [pasta / "visao-geral.png"]:
        if velho.exists():
            velho.unlink()                                  # foto de uma versão mais longa não pode sobrar
    for i, pg in enumerate(doc):
        pg.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False).save(str(pasta / f"pagina-{i + 1:02d}.png"))
    n = doc.page_count
    cols = min(4, n)
    linhas = -(-n // cols)
    tw, th, gap, leg = 150, 150 * 297 / 210, 14, 14
    out = fitz.open()
    p = out.new_page(width=cols * tw + (cols + 1) * gap, height=linhas * (th + leg + gap) + gap)
    p.draw_rect(p.rect, color=None, fill=(0.93, 0.95, 0.96))
    for i in range(n):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + leg + gap)
        r = fitz.Rect(x, y, x + tw, y + th)
        p.draw_rect(r, color=None, fill=(1, 1, 1))
        p.show_pdf_page(r, doc, i)
        alerta = (i + 1) in marcas
        p.draw_rect(r, color=(0.8, 0.15, 0.1) if alerta else (0.75, 0.8, 0.83), width=1.6 if alerta else 0.5)
        rot = f"p. {i + 1}" + (f"  sobra {marcas[i + 1]}%" if alerta else "")
        p.insert_text((x, y + th + 10), rot, fontsize=8, color=(0.8, 0.15, 0.1) if alerta else (0.33, 0.4, 0.45))
    p.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(str(pasta / "visao-geral.png"))


def telas(html_arq, pasta):
    chrome = acha_chrome()
    if not chrome:
        return "sem Chrome: não tirei a foto da tela"
    feitas = []
    with tempfile.TemporaryDirectory() as tmp:
        o = pathlib.Path(tmp) / "doc.html"
        shutil.copyfile(html_arq, o)
        # o Chrome sem janela não abre menos de 500 px de largura: o celular (390 px) vai num iframe e a foto é recortada
        cel = pathlib.Path(tmp) / "celular.html"
        cel.write_text('<!doctype html><body style="margin:0;background:#fff"><iframe src="doc.html" '
                       'style="width:390px;height:2400px;border:0;display:block"></iframe></body>', encoding="utf-8")
        for larg, pagina, corte in ((1280, o, None), (390, cel, 390)):
            dest = pathlib.Path(tmp) / f"tela-{larg}.png"
            subprocess.run([chrome, "--headless", "--disable-gpu", "--no-sandbox", "--use-mock-keychain", f"--user-data-dir={tmp}/perfil",
                            "--no-first-run", "--hide-scrollbars", "--virtual-time-budget=15000",
                            f"--window-size={max(larg, 500)},2400", f"--screenshot={dest}", pagina.as_uri()],
                           capture_output=True, timeout=120)
            if not dest.exists():
                continue
            if corte:
                pix = fitz.Pixmap(str(dest))
                r = fitz.IRect(0, 0, min(corte, pix.width), pix.height)
                novo = fitz.Pixmap(pix.colorspace, r, pix.alpha)
                novo.copy(pix, r)
                novo.save(str(dest))
            shutil.copyfile(dest, pasta / dest.name)
            feitas.append(dest.name)
    return ", ".join(feitas) if feitas else "o Chrome não tirou a foto da tela"


def main():
    ap = argparse.ArgumentParser(description="Confere o PDF e o HTML de um documento VMB")
    ap.add_argument("pdf")
    ap.add_argument("--html", help="o HTML do mesmo documento (padrão: mesmo nome, ao lado do PDF)")
    ap.add_argument("--proibido", action="append", default=[], help="termo que não pode aparecer (repita para vários)")
    ap.add_argument("--limite", type=float, default=0.25, help="sobra máxima de uma página no meio do texto (0,25 = 25%%)")
    ap.add_argument("--fotos", help="pasta das fotos (padrão: <nome>-paginas, ao lado do PDF)")
    ap.add_argument("--sem-fotos", action="store_true")
    ap.add_argument("--sem-tela", action="store_true", help="não tira a foto do HTML na tela")
    a = ap.parse_args()

    pdf = pathlib.Path(a.pdf).resolve()
    if not pdf.exists():
        raise SystemExit(f"Não achei {pdf}")
    harq = pathlib.Path(a.html).resolve() if a.html else pdf.with_suffix(".html")
    h = harq.read_text(encoding="utf-8") if harq.exists() else None
    doc = fitz.open(str(pdf))
    erros, avisos, linhas = [], [], []
    texto_pdf = "\n".join(pg.get_text() for pg in doc)
    texto_h = texto_do_html(h) if h else ""
    linhas.append(f"Páginas: {doc.page_count}")

    # 1. a mesma data e a mesma execução
    kw = doc.metadata.get("keywords", "") or ""
    pdf_data = (re.search(r"vmb:data=([^;]+)", kw) or [None, None])[1]
    pdf_ger = (re.search(r"vmb:gerado=([^;]+)", kw) or [None, None])[1]
    if h is None and pdf_data:
        erros.append(f"não achei o HTML ({harq.name}): o PDF e o HTML vão juntos. Gere os dois de novo.")
    elif h is None:
        avisos.append("PDF sem HTML ao lado e sem a data do documento.py: conferi só o PDF")
    else:
        h_data, h_ger = meta_html(h, "vmb:data"), meta_html(h, "vmb:gerado")
        if not (pdf_data and h_data):
            avisos.append("o PDF ou o HTML não têm a data do documento.py: não deu para comparar")
        elif pdf_data.strip() != h_data.strip():
            erros.append(f"data diferente: HTML {h_data} e PDF {pdf_data.strip()}. Gere os dois de novo, juntos.")
        elif (pdf_ger or "").strip() != (h_ger or "").strip():
            erros.append(f"o HTML ({h_ger}) e o PDF ({(pdf_ger or '').strip()}) não saíram da mesma execução. Gere de novo.")
        else:
            linhas.append(f"Data: {h_data} no HTML e no PDF, gerados juntos ({h_ger})")
            if h_data not in doc[0].get_text():
                erros.append(f"a capa do PDF não mostra a data {h_data}")
        if abs(harq.stat().st_mtime - pdf.stat().st_mtime) > 300:
            avisos.append("o HTML e o PDF foram gravados com mais de 5 minutos de diferença: um deles foi mexido depois")
        npdf = norm(texto_pdf)
        for tag, t in re.findall(r"<(h[23])[^>]*>(.*?)</\1>", h, flags=re.S):
            alvo = norm(html.unescape(re.sub(r"<[^>]+>", " ", t)))
            if alvo and alvo not in npdf:
                nome = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()
                erros.append(f"a seção \"{nome}\" está no HTML e não no PDF: PDF velho?")

    # 2. sobra de página
    quebras = quebras_do_html(h) if h else []
    inicio = [inicio_da_pagina(pg) for pg in doc]
    meio, esperadas, marcas = [], [], {}
    for i, pg in enumerate(doc):
        if i == 0:
            continue                                         # capa
        s = sobra(pg)
        if s <= a.limite:
            continue
        pct = round(s * 100)
        if s >= 0.97:
            erros.append(f"p.{i + 1} está em branco (duas quebras seguidas?). Tire uma delas.")
            marcas[i + 1] = pct
        elif i == doc.page_count - 1:
            esperadas.append(f"p.{i + 1} {pct}% (fim do documento)")
            if s >= 0.85:
                avisos.append(f"a última página (p.{i + 1}) ficou {pct}% em branco: só umas linhas passaram da anterior. "
                              "Encurte o texto ou junte seções para caber numa página a menos.")
        elif any(q and inicio[i + 1].startswith(q) for q in quebras):
            esperadas.append(f"p.{i + 1} {pct}% (a seguinte abre página nova de propósito)")
        else:
            meio.append(f"p.{i + 1} {pct}%")
            marcas[i + 1] = pct
    if meio:
        erros.append(f"página com sobra acima de {round(a.limite * 100)}% no meio do texto: {', '.join(meio)}. "
                     "Mova o texto para antes da tabela ou imagem, encurte, reduza a imagem ou junte seções.")
    linhas.append(f"Sobra acima de {round(a.limite * 100)}%: {len(meio)} no meio do texto"
                  + (f" · esperadas: {'; '.join(esperadas)}" if esperadas else ""))

    # 3. vocabulário, travessão e termos pedidos
    for nome, texto in (("PDF", texto_pdf), ("HTML", texto_h)):
        if not texto:
            continue
        sx = simples(texto)
        for padrao, dica in PROIBIDOS:
            for m in list(re.finditer(padrao, sx))[:3]:
                volta = sx[max(0, m.start() - 40):m.end() + 12]
                if m.group(0) == "crm" and re.search(r"medic|crm\s*[-/]?\s*(?:\d|" + UFS + r"\b)", volta):
                    avisos.append(f"{nome}: \"CRM\" parece o registro do médico (pode); se for sistema, {dica}: {trecho(sx, m.start(), m.end())}")
                else:
                    erros.append(f"{nome}: termo proibido, {dica}: {trecho(sx, m.start(), m.end())}")
        tv = [m for m in re.finditer("\u2014", texto)]
        if tv:
            erros.append(f"{nome}: {len(tv)} travessão(ões) (—). Troque por ponto, vírgula ou dois-pontos. "
                         f"Ex.: {trecho(texto, tv[0].start(), tv[0].end())}")
        mr = list(re.finditer(r"\s–\s", texto))
        if mr:
            avisos.append(f"{nome}: meia-risca (–) como pontuação ({len(mr)}x). Ela só vale em intervalo (2003–2011).")
        for termo in a.proibido:
            t = simples(termo).strip()
            achados = list(re.finditer(r"(?<!\w)" + re.escape(t) + r"(?!\w)", sx)) if t else []
            if achados:
                erros.append(f"{nome}: \"{termo}\" aparece {len(achados)}x: {trecho(sx, achados[0].start(), achados[0].end())}")
        for padrao in CARA_DE_IA:
            m = re.search(padrao, sx)
            if m:
                avisos.append(f"{nome}: palavra com cara de IA ({m.group(0)}): {trecho(sx, m.start(), m.end())}")
        for padrao, dica in FORMATO:
            m = re.search(padrao, texto)
            if m:
                avisos.append(f"{nome}: {dica}: {trecho(texto, m.start(), m.end())}")
    if a.proibido and not any(e.startswith(("PDF: \"", "HTML: \"")) for e in erros):
        linhas.append("Termos pedidos (--proibido): nenhum aparece no PDF nem no HTML")
    if "R$" in texto_pdf and "premissas desta conta" not in simples(texto_pdf):
        avisos.append('tem valor em R$ e não tem o bloco "Premissas desta conta". Se há conta, as premissas vêm no topo.')
    if h and len(h.encode("utf-8")) > 5 * 1024 * 1024:
        avisos.append(f"HTML com {len(h.encode('utf-8')) // (1024 * 1024)} MB: acima de 5 MB pode não abrir no celular")

    # 4. fotos
    if not a.sem_fotos:
        pasta = pathlib.Path(a.fotos).resolve() if a.fotos else pdf.parent / f"{pdf.stem}-paginas"
        fotos(doc, pasta, marcas)
        extra = ""
        if h and not a.sem_tela:
            extra = " · tela: " + telas(harq, pasta)
        linhas.append(f"Fotos: {pasta} (pagina-01.png a pagina-{doc.page_count:02d}.png, visao-geral.png{extra})")

    print(f"Conferência de {pdf.name}")
    for l in linhas:
        print("  " + l)
    for e in erros:
        print("  CORRIGIR: " + e)
    for v in avisos:
        print("  aviso: " + v)
    print(f"Resultado: {'OK' if not erros else 'CORRIGIR'} ({len(erros)} a corrigir, {len(avisos)} aviso(s))")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
