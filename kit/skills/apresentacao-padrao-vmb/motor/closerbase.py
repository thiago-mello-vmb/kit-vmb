# -*- coding: utf-8 -*-
"""Base visual dos decks da Corretora (VMB) — tema claro, padrão dos treinamentos VMB 2026.
Fundo claro, cabeçalho com faixa ciano, rodapé escuro com o logo VMB (sem XP), ícones planos próprios (icones.py).
Independente do curso de sucessão. Gera o HTML autônomo (navegação por teclado) e o PDF (Chrome headless)."""
import html, re, io, base64, pathlib, subprocess, tempfile, shutil
from icones import icone, icone_linha, I as ICONES

AQUI = pathlib.Path(__file__).resolve().parent
LOGOS = AQUI.parent / "Imagens"  # os logos saíram de Seguro/Imagens e Logos em 01/11/2026

# ---------------------------------------------------------------- tokens
BG, CARD, INK, BODY, MUTED = "#F7F9FA", "#FFFFFF", "#16232F", "#33424E", "#6B7A86"
LINE, C, CD, CL, DARK = "#DCE3E8", "#12B6D3", "#0A8CA3", "#E3F6FA", "#111A21"
AMBAR, VERDE, CORAL = "#F5B940", "#45B87B", "#EE7B6A"
TITLE = "Montserrat,Inter,sans-serif"
CFG = {"left": "", "titulo": ""}


def _logo_b64(nome):
    from PIL import Image
    im = Image.open(LOGOS / nome).convert("RGBA")
    im = im.crop(im.getbbox())
    buf = io.BytesIO(); im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


LOGO_BRANCA = _logo_b64("VMB - LOGO BRANCA.png")
LOGO_PRETA = _logo_b64("VMB - LOGO PRETA.png")
# Os decks da VMB Plataforma trocam a marca com marca_plataforma.aplica() (26/10/2026); os demais seguem com estes valores.
LOGO_RODAPE = None            # logo do rodapé, se for diferente da LOGO_BRANCA (versão para tamanho pequeno)
LOGO_ALT = "VMB Invest"


def rich(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", rf'<strong style="font-weight:700;color:{INK}">\1</strong>', t)
    t = re.sub(r"(?<![\w*])\*(?!\*)([^*]+?)\*(?![\w*])", r"<em>\1</em>", t)
    return re.sub(r"==(.+?)==", rf'<span style="color:{CD};font-weight:700">\1</span>', t)


def attr(t):
    return html.escape(t, quote=True)


def icon(nome, size=48, fundo=None, d=1, cor=None):
    """Ícone de traço, uma cor só, sem disco. `fundo` é ignorado (mantido por compatibilidade)."""
    return icone_linha(nome, size, cor or INK, 2.2 if size <= 72 else 1.8, d)


# ---------------------------------------------------------------- moldura do slide
def section(n, label_, notes, inner, fonte="", variant="normal"):
    """Slide padrão: cabeçalho com faixa ciano, conteúdo, rodapé escuro com fonte e logo."""
    if variant in ("secao", "escuro"):
        topo_bg, topo_cor, corpo_bg = DARK, "#C9D4DA", DARK
    else:
        topo_bg, topo_cor, corpo_bg = BG, INK, BG
    head = (f'<header style="flex:none;height:86px;display:flex;align-items:center;justify-content:space-between;padding:0 96px;'
            f'background:{topo_bg};border-bottom:{"1px solid #2A3944" if variant in ("secao", "escuro") else "6px solid " + C}">'
            f'<span style="font-family:Inter,sans-serif;font-size:24px;letter-spacing:0.04em;color:{topo_cor}">'
            f'{CFG["left"]}</span><span style="font-family:Inter,sans-serif;font-size:22px;color:{topo_cor};opacity:0.7">{n:02d}</span></header>')
    foot = (f'<footer style="flex:none;height:84px;display:flex;align-items:center;justify-content:space-between;gap:40px;padding:0 96px;background:{DARK}">'
            f'<span style="font-family:Inter,sans-serif;font-size:20px;color:#9FB0BA;line-height:1.3">{rich(fonte) if fonte else ""}</span>'
            f'<img src="{LOGO_RODAPE or LOGO_BRANCA}" alt="{LOGO_ALT}" style="height:{34 if LOGO_RODAPE else 40}px;width:auto;flex:none"/></footer>')
    label_ = label_.replace("==", "").replace("**", "")
    return (f'<section data-label="{attr(label_)}" data-speaker-notes="{attr(notes)}" '
            f'style="display:flex;flex-direction:column;background:{corpo_bg};color:{"#FFFFFF" if variant in ("secao", "escuro") else INK};font-family:Inter,sans-serif">\n'
            f'{head}<main style="flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;padding:44px 96px 40px">{inner}</main>{foot}\n</section>\n')


def heading(eyebrow, title, size=54):
    return ('<div style="display:flex;flex-direction:column;gap:14px">'
            f'<p data-r="" data-d="1" style="margin:0;font-family:{TITLE};font-size:24px;font-weight:800;letter-spacing:0.14em;text-transform:uppercase;color:{C}">{rich(eyebrow)}</p>'
            f'<h2 data-r="" data-d="1" style="margin:0;font-family:{TITLE};font-weight:700;font-size:{size}px;line-height:1.12;letter-spacing:-0.01em;color:{INK}">{rich(title)}</h2></div>')


def stack(*parts, gap=40):
    return f'<div style="display:flex;flex-direction:column;gap:{gap}px">' + "".join(parts) + "</div>"


def grid(items, cols, gap=24, align="stretch"):
    return (f'<div style="display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:{gap}px;align-items:{align}">'
            + "".join(items) + "</div>")


def label(t, color=MUTED):
    return f'<span style="font-family:{TITLE};font-size:20px;font-weight:800;letter-spacing:0.12em;text-transform:uppercase;color:{color}">{rich(t)}</span>'


def p(t, fs=30, color=BODY, d=2, extra=""):
    return f'<p data-r="" data-d="{d}" style="margin:0;font-size:{fs}px;line-height:1.4;color:{color};{extra}">{rich(t)}</p>'


def rodape(t, d=9):
    return (f'<p data-r="" data-d="{d}" style="margin:0;padding:16px 24px;background:{CL};border-left:5px solid {C};'
            f'font-size:27px;line-height:1.4;color:{INK}">{rich(t)}</p>')


SOMBRA = "box-shadow:0 0 0 1px #DCE3E8"  # sem desfoque: sombras borradas viram blocos cinza no PDF


def card(ic, title, text, d=1, accent=False, isize=88, fs=26, tfs=30, pad="30px 30px", fundo="ciano"):
    top = f"border-top:6px solid {C if accent else LINE}"
    body = f'<span style="font-size:{fs}px;line-height:1.4;color:{BODY}">{rich(text)}</span>' if text else ""
    return (f'<div data-r="" data-d="{d}" style="background:{CARD};padding:{pad};display:flex;flex-direction:column;gap:16px;{top};{SOMBRA};border-radius:6px">'
            f'{icon(ic, isize, fundo, d)}'
            f'<span style="font-family:{TITLE};font-size:{tfs}px;font-weight:700;line-height:1.2;color:{CD if accent else INK}">{rich(title)}</span>{body}</div>')


def chip(ic, text, d=1, accent=False, fs=28, isize=64, pad="20px 28px", fundo="ciano"):
    return (f'<div data-r="" data-d="{d}" style="display:flex;align-items:center;gap:24px;background:{CL if accent else CARD};padding:{pad};'
            f'border-left:6px solid {C if accent else LINE};border-radius:4px">{icon(ic, isize, "branco" if accent else fundo, d)}'
            f'<span style="font-size:{fs}px;line-height:1.38;color:{INK}">{rich(text)}</span></div>')


def numeros(itens, d0=1, size=96):
    """Números grandes: itens = [(numero, legenda, destaque)]"""
    cels = "".join(
        f'<div data-r="" data-d="{min(i+d0,10)}" style="background:{C if acc else CARD};padding:30px 34px;display:flex;flex-direction:column;gap:12px;border-radius:6px;{SOMBRA}">'
        f'<span style="font-family:{TITLE};font-size:{size}px;font-weight:800;line-height:1;letter-spacing:-0.02em;color:{"#FFFFFF" if acc else CD};white-space:nowrap">{num}</span>'
        f'<span style="font-size:26px;line-height:1.35;color:{"#FFFFFF" if acc else BODY}">{rich(leg).replace(f"color:{INK}", "color:#FFFFFF") if acc else rich(leg)}</span></div>'
        for i, (num, leg, acc) in enumerate(itens))
    return f'<div style="display:grid;grid-template-columns:repeat({len(itens)},minmax(0,1fr));gap:24px">{cels}</div>'


def topicos(items, fs=30, d0=2, isize=64, gap=22):
    """Lista: ícone + frase. items = [(ícone, texto)] ou [(ícone, texto, destaque)]"""
    out = []
    for i, it in enumerate(items):
        ic, txt = it[0], it[1]
        acc = it[2] if len(it) > 2 else False
        borda = "" if i == 0 else f"border-top:1px solid {LINE};padding-top:{gap}px;"
        out.append(f'<div data-r="" data-d="{min(i+d0,10)}" style="display:grid;grid-template-columns:{isize}px minmax(0,1fr);gap:28px;align-items:center;{borda}">'
                   f'{icon(ic, isize, "ciano" if acc else "cinza", min(i+d0,10))}'
                   f'<span style="font-size:{fs}px;line-height:1.38;color:{INK if acc else BODY};{"font-weight:600" if acc else ""}">{rich(txt)}</span></div>')
    return f'<div style="display:flex;flex-direction:column;gap:{gap}px">' + "".join(out) + "</div>"


def faixas(items, fs=30, d0=3):
    out = []
    for i, it in enumerate(items):
        lab, txt = it[0], it[1]
        acc = it[2] if len(it) > 2 else False
        borda = "" if i == 0 else f"border-top:1px solid {LINE};padding-top:22px;"
        out.append(f'<div data-r="" data-d="{min(i+d0,10)}" style="display:flex;flex-direction:column;gap:8px;{borda}">'
                   f'{label(lab, C if acc else MUTED)}<span style="font-size:{fs}px;line-height:1.38;color:{INK}">{rich(txt)}</span></div>')
    return '<div style="display:flex;flex-direction:column;gap:22px">' + "".join(out) + "</div>"


def slide_topicos(n, eyebrow, title, cena, items, fonte, notes, fs=30, vis=300, rodape_=None, isize=60, fundo="ciano"):
    extra = rodape(rodape_) if rodape_ else ""
    inner = stack(heading(eyebrow, title),
                  f'<div style="display:grid;grid-template-columns:{vis}px minmax(0,1fr);gap:72px;align-items:center">'
                  f'<div style="display:flex;justify-content:center">{icon(cena, vis, fundo, 1)}</div>'
                  f'{topicos(items, fs, 2, isize)}</div>' + extra, gap=34)
    return section(n, title, notes, inner, fonte)


def visual_texto(n, eyebrow, title, visual, items, fonte, notes, fs=28, vw=720, gap=64, rodape_=None):
    extra = [rodape(rodape_)] if rodape_ else []
    inner = stack(heading(eyebrow, title),
                  f'<div style="display:grid;grid-template-columns:{vw}px minmax(0,1fr);gap:{gap}px;align-items:center">{visual}{faixas(items, fs)}</div>', *extra, gap=30)
    return section(n, title, notes, inner, fonte)


def duas_colunas(n, eyebrow, title, esq, dir_, fonte, notes, fs=28, rodape_=None):
    """esq/dir_ = (ícone, título, [linhas])"""
    def col(c, acc, d):
        ic, tit, linhas = c
        lis = "".join(f'<li data-r="" data-d="{min(d+i+1,10)}" style="display:flex;gap:16px;align-items:baseline;font-size:{fs}px;line-height:1.4;color:{INK}">'
                      f'<span style="width:10px;height:10px;border-radius:2px;flex:none;background:{C if acc else MUTED};transform:translateY(-5px)"></span><span>{rich(l)}</span></li>'
                      for i, l in enumerate(linhas))
        return (f'<div data-r="" data-d="{d}" style="background:{CARD};border-radius:6px;{SOMBRA};border-top:6px solid {C if acc else LINE};padding:30px 34px;display:flex;flex-direction:column;gap:20px">'
                f'<div style="display:flex;align-items:center;gap:22px">{icon(ic, 96, "ciano" if acc else "cinza", d)}'
                f'<span style="font-family:{TITLE};font-size:36px;font-weight:700;line-height:1.15;color:{CD if acc else INK}">{rich(tit)}</span></div>'
                f'<ul style="margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:14px">{lis}</ul></div>')
    extra = rodape(rodape_) if rodape_ else ""
    inner = stack(heading(eyebrow, title),
                  f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:32px;align-items:stretch">{col(esq, True, 2)}{col(dir_, False, 4)}</div>' + extra, gap=30)
    return section(n, title, notes, inner, fonte)


def passos(n, eyebrow, title, itens, fonte, notes, fs=26, rodape_=None):
    """Linha de passos numerados. itens = [(ícone, título, linha)]"""
    cels = []
    for i, (ic, tit, linha) in enumerate(itens):
        cels.append(f'<div data-r="" data-d="{i+2}" style="background:{CARD};border-radius:6px;{SOMBRA};padding:26px 22px;display:flex;flex-direction:column;gap:14px;align-items:flex-start;position:relative">'
                    f'<div style="display:flex;align-items:center;justify-content:space-between;width:100%">{icon(ic, 84, "ciano", i+2)}'
                    f'<span style="font-family:{TITLE};font-size:56px;font-weight:800;line-height:1;color:{CL}">{i+1}</span></div>'
                    f'<span style="font-family:{TITLE};font-size:{fs+3}px;font-weight:700;line-height:1.2;color:{INK}">{rich(tit)}</span>'
                    f'<span style="font-size:{fs-1}px;line-height:1.4;color:{BODY}">{rich(linha)}</span></div>')
    seta = f'<div style="display:flex;align-items:center;justify-content:center">{icon("seta", 40, None)}</div>'
    cols = " 40px ".join(["minmax(0,1fr)"] * len(itens))
    corpo = f'<div style="display:grid;grid-template-columns:{cols};gap:12px;align-items:stretch">' + seta.join(cels) + "</div>"
    extra = [rodape(rodape_)] if rodape_ else []
    return section(n, title, notes, stack(heading(eyebrow, title), corpo, *extra, gap=40), fonte)


def tabela(n, eyebrow, title, cab, linhas, fonte, notes, qw=300, fs=27, rodape_=None, acc_col=None):
    ncol = len(cab)
    acc_col = (ncol - 1) if acc_col is None else acc_col
    grade = f"grid-template-columns:{qw}px " + " ".join(["minmax(0,1fr)"] * (ncol - 1))
    head = (f'<div style="display:grid;{grade};gap:28px;padding:0 24px 12px">'
            + "".join(label(c, CD if j == acc_col else MUTED) for j, c in enumerate(cab)) + "</div>")
    rows = "".join(
        f'<div data-r="" data-d="{min(i+2,10)}" style="display:grid;{grade};gap:28px;align-items:center;background:{CARD};padding:18px 24px;border-radius:6px;{SOMBRA}">'
        f'<span style="font-family:{TITLE};font-size:{fs+2}px;font-weight:700;line-height:1.25;color:{CD}">{rich(l[0])}</span>'
        + "".join(f'<span style="font-size:{fs}px;line-height:1.35;color:{INK if j + 1 == acc_col else BODY}">{rich(t)}</span>' for j, t in enumerate(l[1:])) + "</div>"
        for i, l in enumerate(linhas))
    partes = [heading(eyebrow, title), '<div style="display:flex;flex-direction:column;gap:12px">' + head + rows + "</div>"]
    if rodape_:
        partes.append(rodape(rodape_))
    return section(n, title, notes, stack(*partes, gap=30), fonte)


def secao(n, num, title, apoio, notes, ic):
    inner = ('<div style="display:flex;align-items:center;justify-content:space-between;gap:60px">'
             '<div style="display:flex;flex-direction:column;gap:28px">'
             f'<span data-r="" data-d="1" style="font-family:{TITLE};font-size:30px;font-weight:800;letter-spacing:0.2em;color:#FFFFFF;opacity:0.85">PARTE {num}</span>'
             f'<h2 data-r="" data-d="2" style="margin:0;font-family:{TITLE};font-weight:800;font-size:112px;line-height:1;letter-spacing:-0.02em;color:#FFFFFF">{rich(title)}</h2>'
             f'<p data-r="" data-d="3" style="margin:0;font-size:38px;color:#FFFFFF;opacity:0.92">{rich(apoio)}</p></div>'
             f'{icon(ic, 340, "branco", 2)}</div>')
    return section(n, f"Parte {num} · {title}", notes, inner, "", variant="secao")


def doutrina(linha1, linha2, notas, ic="chave", eyebrow="A frase desta aula"):
    """Frase de efeito em duas linhas: a segunda em destaque."""
    def _d(n):
        inner = ('<div style="display:flex;align-items:center;justify-content:space-between;gap:80px">'
                 '<div style="display:flex;flex-direction:column;gap:30px;max-width:1240px">'
                 f'{label(eyebrow, C)}'
                 f'<p data-r="" data-d="1" style="margin:0;font-family:{TITLE};font-size:70px;font-weight:600;line-height:1.15;color:{MUTED}">{rich(linha1)}</p>'
                 f'<p data-r="" data-d="3" style="margin:0;font-family:{TITLE};font-size:84px;font-weight:800;line-height:1.1;letter-spacing:-0.01em;color:{INK}">{rich(linha2)}</p>'
                 f'<div data-r="" data-d="4" style="width:160px;height:8px;background:{C}"></div></div>'
                 f'{icon(ic, 330, "ciano", 2)}</div>')
        return section(n, eyebrow, notas, inner, "")
    return _d


def capa(eyebrow, titulo, sub, icones_, notas, data="Outubro de 2026"):
    def _c(n):
        cores = ["ciano", "ambar", "verde", "coral"]
        mosaico = "".join(f'<div data-pop="" data-d="{i+2}">{icon(ic, 210, cores[i % 4], i+2)}</div>' for i, ic in enumerate(icones_))
        inner = ('<div style="display:grid;grid-template-columns:minmax(0,1fr) 520px;gap:80px;align-items:center">'
                 '<div style="display:flex;flex-direction:column;gap:34px">'
                 f'<img src="{LOGO_PRETA}" alt="{LOGO_ALT}" data-r="" data-d="1" style="height:70px;width:auto;align-self:flex-start"/>'
                 f'{label(eyebrow, C)}'
                 f'<h1 data-r="" data-d="2" style="margin:0;font-family:{TITLE};font-weight:800;font-size:132px;line-height:0.98;letter-spacing:-0.03em;color:{INK}">{rich(titulo).replace(chr(10), "<br>")}</h1>'
                 f'<div data-r="" data-d="3" style="width:180px;height:10px;background:{C}"></div>'
                 f'<p data-r="" data-d="3" style="margin:0;font-size:38px;color:{BODY}">{rich(sub)}</p></div>'
                 f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:40px;justify-items:center">{mosaico}</div></div>')
        return section(n, "Capa", notas, inner, data)
    return _c


AULAS = [("A VMB", "e o cliente"), ("A carteira", "e o processo"), ("Os perfis", "e a R1"), ("A R2", "com o FP"),
         ("Icatu", "e Allianz"), ("MAG, MetLife,", "Azos e XP"), ("Operacional", ""), ("Simulação", "de perfil"), ("Pós-venda", "e revisão")]


def svg_text(x, y, t, size=26, color=INK, weight=400, anchor="middle", family="Inter,sans-serif"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}">{html.escape(t)}</text>')


def trilha(idx, frase):
    def _t(n):
        W, y = 1728, 230
        xs = [96 + i * 192 for i in range(9)]
        g = [f'<svg viewBox="0 0 {W} 440" width="{W}" height="440" style="display:block;max-width:100%;height:auto" aria-hidden="true">']
        g.append(f'<rect x="{xs[0]-80}" y="40" width="{xs[1]-xs[0]+160}" height="56" rx="28" fill="{C}"/>')
        g.append(svg_text((xs[0] + xs[1]) / 2, 77, "BASE · TODA A CORRETORA", 22, "#FFFFFF", 800, family=TITLE))
        g.append(f'<rect x="{xs[2]-80}" y="40" width="{xs[8]-xs[2]+160}" height="56" rx="28" fill="{CL}"/>')
        g.append(svg_text((xs[2] + xs[8]) / 2, 77, "FORMAÇÃO DO CLOSER", 22, CD, 800, family=TITLE))
        g.append(f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>')
        if idx > 0:
            g.append(f'<line x1="{xs[0]}" y1="{y}" x2="{xs[idx]}" y2="{y}" stroke="{C}" stroke-width="6" stroke-linecap="round"/>')
        for i, x in enumerate(xs):
            on = i == idx
            g.append(f'<circle cx="{x}" cy="{y}" r="{46 if on else 34}" fill="{C if on else "#FFFFFF"}" stroke="{C if on or i < idx else LINE}" stroke-width="5"/>')
            g.append(svg_text(x, y + 12, str(i + 1), 34 if on else 28, "#FFFFFF" if on else INK, 800, family=TITLE))
            for k, t in enumerate(AULAS[i]):
                if t:
                    g.append(svg_text(x, y + 100 + 30 * k, t, 23, INK if on else MUTED, 700 if on else 400))
        g.append("</svg>")
        inner = stack(heading("O curso", "Nove encontros de uma hora"), "".join(g), rodape(frase, 4), gap=24)
        return section(n, "O curso em 9 encontros",
                       "Ementa v3.0: 9 encontros de 60 minutos. Encontros 1 e 2 são a base de toda a Corretora; do 3 ao 9, a formação do closer. Sucessão é um curso à parte.",
                       inner, "Ementa do curso · v3.0")
    return _t


def hbars(rows, d=3, fs=24):
    """Barras horizontais: rows = [(rótulo, %, texto, destaque)]"""
    rs = "".join(f'<div data-r="" data-d="{min(d+i,10)}" style="display:flex;flex-direction:column;gap:6px">'
                 f'<div style="display:flex;justify-content:space-between;font-size:{fs}px"><span style="color:{BODY}">{rich(a)}</span>'
                 f'<span style="font-weight:700;color:{CD if acc else INK}">{lab}</span></div>'
                 f'<div style="height:14px;background:{CL};border-radius:7px"><div style="height:14px;width:{v}%;background:{C if acc else "#7FD3E3"};border-radius:7px"></div></div></div>'
                 for i, (a, v, lab, acc) in enumerate(rows))
    return f'<div style="display:flex;flex-direction:column;gap:14px">{rs}</div>'


def piramide(cx, base_y, B, T, H, camadas, fs=30, sub_fs=21, acc=(), cores=None):
    """Pirâmide em camadas (de baixo para cima). Devolve (svg_parts, centros)."""
    out, centros = [], []
    n = len(camadas)
    h = H / n
    cores = cores or ["#D5EEF4", "#C2E7F0", "#AEDFEB", "#9AD7E6", "#86CFE1"]
    for i, (rot, sub) in enumerate(camadas):
        y0 = base_y - i * h
        y1 = y0 - h + 8
        w0 = B - (B - T) * (i * h) / H
        w1 = B - (B - T) * ((i + 1) * h - 8) / H
        cor = C if i in acc else cores[min(i, len(cores) - 1)]
        pts = f"{cx-w0/2:.0f},{y0:.0f} {cx+w0/2:.0f},{y0:.0f} {cx+w1/2:.0f},{y1:.0f} {cx-w1/2:.0f},{y1:.0f}"
        out.append(f'<polygon points="{pts}" fill="{cor}"/>')
        ym = (y0 + y1) / 2
        tcor = "#FFFFFF" if i in acc else INK
        if sub:
            out.append(svg_text(cx, ym - 2, rot, fs, tcor, 700, family=TITLE))
            out.append(svg_text(cx, ym + sub_fs + 8, sub, sub_fs, tcor if i in acc else BODY, 400))
        else:
            out.append(svg_text(cx, ym + fs / 3, rot, fs, tcor, 700, family=TITLE))
        centros.append((cx, ym, w0, w1))
    return out, centros


# ================================================================ versão sóbria (03/10/2026)
# Substitui as peças acima: sem discos coloridos, sem figuras grandes, ícones de traço,
# seções e frases de efeito em azul-marinho. Pesos tipográficos até 700.

def heading(eyebrow, title, size=52):
    return ('<div style="display:flex;flex-direction:column;gap:14px">'
            f'<p data-r="" data-d="1" style="margin:0;font-family:Inter,sans-serif;font-size:21px;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:{CD}">{rich(eyebrow)}</p>'
            f'<h2 data-r="" data-d="1" style="margin:0;font-family:{TITLE};font-weight:700;font-size:{size}px;line-height:1.14;letter-spacing:-0.015em;color:{INK}">{rich(title)}</h2></div>')


def label(t, color=MUTED):
    return f'<span style="font-family:Inter,sans-serif;font-size:19px;font-weight:700;letter-spacing:0.14em;text-transform:uppercase;color:{color}">{rich(t)}</span>'


def rodape(t, d=9):
    # data-passo: o recado aparece no 1º clique (Thiago, 01/11/2026: "animações internas também, 2 por slide")
    return (f'<p data-r="" data-d="{d}" data-passo="" style="margin:0;padding:4px 0 4px 24px;border-left:4px solid {C};'
            f'font-size:27px;line-height:1.4;color:{INK}">{rich(t)}</p>')


def card(ic, title, text, d=1, accent=False, isize=48, fs=26, tfs=30, pad="30px 30px", fundo=None):
    isize = min(isize, 56)
    top = f"border-top:4px solid {C if accent else INK}"
    body = f'<span style="font-size:{fs}px;line-height:1.42;color:{BODY}">{rich(text)}</span>' if text else ""
    return (f'<div data-r="" data-d="{d}" style="background:{CARD};padding:{pad};display:flex;flex-direction:column;gap:16px;{top};{SOMBRA}">'
            f'{icon(ic, isize, d=d, cor=CD if accent else INK)}'
            f'<span style="font-family:{TITLE};font-size:{tfs}px;font-weight:700;line-height:1.2;color:{INK}">{rich(title)}</span>{body}</div>')


def chip(ic, text, d=1, accent=False, fs=28, isize=44, pad="20px 28px", fundo=None):
    return (f'<div data-r="" data-d="{d}" style="display:flex;align-items:center;gap:24px;background:{CARD};padding:{pad};{SOMBRA};'
            f'border-left:4px solid {C if accent else INK}">{icon(ic, min(isize, 48), d=d, cor=CD if accent else INK)}'
            f'<span style="font-size:{fs}px;line-height:1.38;color:{INK}">{rich(text)}</span></div>')


def numeros(itens, d0=1, size=96):
    cels = "".join(
        f'<div data-r="" data-d="{min(i+d0,10)}" style="background:{DARK if acc else CARD};padding:30px 34px;display:flex;flex-direction:column;gap:12px;{"" if acc else SOMBRA};border-top:4px solid {C if acc else INK}">'
        f'<span style="font-family:{TITLE};font-size:{size}px;font-weight:700;line-height:1;letter-spacing:-0.02em;color:{C if acc else INK};white-space:nowrap">{num}</span>'
        f'<span style="font-size:26px;line-height:1.35;color:{"#C9D4DA" if acc else BODY}">{rich(leg).replace(f"color:{INK}", "color:#FFFFFF") if acc else rich(leg)}</span></div>'
        for i, (num, leg, acc) in enumerate(itens))
    return f'<div style="display:grid;grid-template-columns:repeat({len(itens)},minmax(0,1fr));gap:24px">{cels}</div>'


def numeros_soltos(itens, colunas=2, d=2, size=76, fs=27):
    """Números soltos, sem cartão: o número grande e a legenda, centrados na célula; o espaço em branco faz o papel do cartão.
    Aprovado pelo Thiago em 08/11/2026 (DNA do slide, teste 01). Bom ao lado de um desenho ou mosaico forte.
    itens = [(número, legenda)]; o trecho da legenda entre == sai em ciano escuro."""
    cels = "".join(
        f'<div data-r="" data-d="{d}" style="display:flex;flex-direction:column;align-items:center;gap:22px;text-align:center">'
        f'<span style="font-family:{TITLE};font-size:{size}px;font-weight:700;line-height:1;letter-spacing:-0.02em;color:{INK};white-space:nowrap">{num}</span>'
        f'<span style="font-size:{fs}px;line-height:1.38;color:{BODY};max-width:430px">{rich(leg)}</span></div>'
        for num, leg in itens)
    return (f'<div style="display:grid;grid-template-columns:repeat({colunas},minmax(0,1fr));column-gap:56px;row-gap:96px;align-items:start">'
            f'{cels}</div>')


def topicos(items, fs=30, d0=2, isize=44, gap=22):
    out = []
    for i, it in enumerate(items):
        ic, txt = it[0], it[1]
        acc = it[2] if len(it) > 2 else False
        borda = "" if i == 0 else f"border-top:1px solid {LINE};padding-top:{gap}px;"
        out.append(f'<div data-r="" data-d="{min(i+d0,10)}" style="display:grid;grid-template-columns:48px minmax(0,1fr);gap:28px;align-items:center;{borda}">'
                   f'{icon(ic, 44, d=min(i+d0,10), cor=CD if acc else INK)}'
                   f'<span style="font-size:{fs}px;line-height:1.4;color:{INK if acc else BODY};{"font-weight:600" if acc else ""}">{rich(txt)}</span></div>')
    return f'<div style="display:flex;flex-direction:column;gap:{gap}px">' + "".join(out) + "</div>"


def slide_topicos(n, eyebrow, title, cena, items, fonte, notes, fs=30, vis=300, rodape_=None, isize=44, fundo=None):
    """Sem figura grande: título, tópicos em largura cheia e a nota de rodapé."""
    extra = rodape(rodape_) if rodape_ else ""
    inner = stack(heading(eyebrow, title), f'<div style="max-width:1560px">{topicos(items, fs, 2)}</div>' + extra, gap=36)
    return section(n, title, notes, inner, fonte)


def duas_colunas(n, eyebrow, title, esq, dir_, fonte, notes, fs=28, rodape_=None):
    def col(c, acc, d):
        ic, tit, linhas = c
        lis = "".join(f'<li data-r="" data-d="{min(d+i+1,10)}" style="display:flex;gap:16px;align-items:baseline;font-size:{fs}px;line-height:1.42;color:{INK}">'
                      f'<span style="width:8px;height:8px;flex:none;background:{C if acc else INK};transform:translateY(-6px)"></span><span>{rich(l)}</span></li>'
                      for i, l in enumerate(linhas))
        return (f'<div data-r="" data-d="{d}" style="background:{CARD};{SOMBRA};border-top:4px solid {C if acc else INK};padding:30px 34px;display:flex;flex-direction:column;gap:22px">'
                f'<div style="display:flex;align-items:center;gap:18px">{icon(ic, 48, d=d, cor=CD if acc else INK)}'
                f'<span style="font-family:{TITLE};font-size:34px;font-weight:700;line-height:1.15;color:{INK}">{rich(tit)}</span></div>'
                f'<ul style="margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:14px">{lis}</ul></div>')
    extra = rodape(rodape_) if rodape_ else ""
    inner = stack(heading(eyebrow, title),
                  f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:32px;align-items:stretch">{col(esq, True, 2)}{col(dir_, False, 4)}</div>' + extra, gap=32)
    return section(n, title, notes, inner, fonte)


def passos(n, eyebrow, title, itens, fonte, notes, fs=26, rodape_=None):
    cels = []
    for i, (ic, tit, linha) in enumerate(itens):
        cels.append(f'<div data-r="" data-d="{i+2}" style="background:{CARD};{SOMBRA};border-top:4px solid {C if i in (2, 3) else INK};padding:26px 22px;display:flex;flex-direction:column;gap:14px">'
                    f'<div style="display:flex;align-items:center;justify-content:space-between;width:100%">'
                    f'<span style="font-family:{TITLE};font-size:48px;font-weight:700;line-height:1;color:{CD if i in (2, 3) else INK}">0{i+1}</span>{icon(ic, 40, d=i+2, cor=MUTED)}</div>'
                    f'<span style="font-family:{TITLE};font-size:{fs+3}px;font-weight:700;line-height:1.2;color:{INK}">{rich(tit)}</span>'
                    f'<span style="font-size:{fs-1}px;line-height:1.42;color:{BODY}">{rich(linha)}</span></div>')
    seta = f'<div style="display:flex;align-items:center;justify-content:center">{icon("seta", 32, cor=MUTED)}</div>'
    cols = " 36px ".join(["minmax(0,1fr)"] * len(itens))
    corpo = f'<div style="display:grid;grid-template-columns:{cols};gap:10px;align-items:stretch">' + seta.join(cels) + "</div>"
    extra = [rodape(rodape_)] if rodape_ else []
    return section(n, title, notes, stack(heading(eyebrow, title), corpo, *extra, gap=40), fonte)


def secao(n, num, title, apoio, notes, ic=None):
    inner = ('<div style="display:flex;flex-direction:column;gap:30px;max-width:1500px">'
             f'<span data-r="" data-d="1" style="font-family:{TITLE};font-size:150px;font-weight:700;line-height:0.9;color:{C}">{num}</span>'
             f'<div data-r="" data-d="2" style="width:120px;height:4px;background:{C}"></div>'
             f'<h2 data-r="" data-d="2" style="margin:0;font-family:{TITLE};font-weight:700;font-size:92px;line-height:1.02;letter-spacing:-0.02em;color:#FFFFFF">{rich(title)}</h2>'
             f'<p data-r="" data-d="3" style="margin:0;font-size:34px;color:#9FB0BA">{rich(apoio)}</p></div>')
    return section(n, f"Parte {num} · {title}", notes, inner, "", variant="secao")


def doutrina(linha1, linha2, notas, ic=None, eyebrow="A frase desta aula", forte=2):
    """Frase de efeito em duas linhas. forte=1: a primeira linha é a principal; forte=2: a segunda."""
    def _d(n):
        cy = lambda t: rich(t).replace(f'color:{CD};font-weight:700', f'color:{C};font-weight:700')
        grande = f'margin:0;font-family:{TITLE};font-size:84px;font-weight:700;line-height:1.1;letter-spacing:-0.015em;color:#FFFFFF'
        menor = f'margin:0;font-family:{TITLE};font-size:60px;font-weight:500;line-height:1.2;color:#9FB0BA'
        st1, st2 = (grande, menor) if forte == 1 else (menor, grande)
        inner = ('<div style="display:flex;flex-direction:column;gap:30px;max-width:1500px">'
                 f'{label(eyebrow, C)}'
                 f'<p data-r="" data-d="1" style="{st1}">{cy(linha1)}</p>'
                 f'<p data-r="" data-d="3" style="{st2}">{cy(linha2)}</p>'
                 f'<div data-r="" data-d="4" style="width:140px;height:4px;background:{C}"></div></div>')
        return section(n, eyebrow, notas, inner, "", variant="escuro")
    return _d


def capa(eyebrow, titulo, sub, icones_, notas, data="Outubro de 2026"):
    def _c(n):
        linhas = "".join(f'<circle cx="1520" cy="760" r="{r}" fill="none" stroke="{C}" stroke-opacity="{op}" stroke-width="2"/>'
                         for r, op in [(220, .55), (330, .35), (440, .22), (550, .14), (660, .09)])
        inner = ('<svg viewBox="0 0 1920 1080" width="1920" height="1080" style="position:absolute;inset:0" aria-hidden="true">' + linhas + '</svg>'
                 '<div style="position:relative;display:flex;flex-direction:column;justify-content:space-between;height:100%;padding:96px 120px 80px;box-sizing:border-box">'
                 f'<img src="{LOGO_BRANCA}" alt="{LOGO_ALT}" data-r="" data-d="1" style="height:64px;width:auto;align-self:flex-start"/>'
                 '<div style="display:flex;flex-direction:column;gap:34px;max-width:1250px">'
                 f'{label(eyebrow, C)}'
                 f'<h1 data-r="" data-d="2" style="margin:0;font-family:{TITLE};font-weight:700;font-size:104px;line-height:1.02;letter-spacing:-0.025em;color:#FFFFFF">{rich(titulo).replace(chr(10), "<br>")}</h1>'
                 f'<div data-r="" data-d="3" style="width:160px;height:5px;background:{C}"></div>'
                 f'<p data-r="" data-d="3" style="margin:0;font-family:{TITLE};font-size:44px;font-weight:500;color:#C9D4DA">{rich(sub)}</p></div>'
                 f'<span data-r="" data-d="4" style="font-size:22px;letter-spacing:0.06em;color:#7F919D">{data} · uso interno</span></div>')
        return (f'<section data-label="Capa" data-speaker-notes="{attr(notas)}" style="position:relative;background:{DARK};color:#FFFFFF;font-family:Inter,sans-serif">'
                f'{inner}</section>\n')
    return _c


def trilha(idx, frase):
    def _t(n):
        W, y = 1728, 230
        xs = [96 + i * 192 for i in range(9)]
        g = [f'<svg viewBox="0 0 {W} 430" width="{W}" height="430" style="display:block;max-width:100%;height:auto" aria-hidden="true">']
        g.append(f'<path d="M{xs[0]-60} 110 V90 H{xs[1]+60} V110" fill="none" stroke="{C}" stroke-width="3"/>')
        g.append(svg_text((xs[0] + xs[1]) / 2, 74, "BASE · TODA A CORRETORA", 20, CD, 700))
        g.append(f'<path d="M{xs[2]-60} 110 V90 H{xs[8]+60} V110" fill="none" stroke="{INK}" stroke-width="2"/>')
        g.append(svg_text((xs[2] + xs[8]) / 2, 74, "FORMAÇÃO DO CLOSER", 20, INK, 700))
        g.append(f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="{LINE}" stroke-width="3"/>')
        for i, x in enumerate(xs):
            on = i == idx
            g.append(f'<circle cx="{x}" cy="{y}" r="{38 if on else 30}" fill="{INK if on else "#FFFFFF"}" stroke="{INK if on else "#AEBCC5"}" stroke-width="2.5"/>')
            g.append(svg_text(x, y + 10, str(i + 1), 30 if on else 26, "#FFFFFF" if on else INK, 700, family=TITLE))
            for k, t in enumerate(AULAS[i]):
                if t:
                    g.append(svg_text(x, y + 96 + 30 * k, t, 22, INK if on else MUTED, 700 if on else 400))
        g.append("</svg>")
        inner = stack(heading("O curso", "Nove encontros de uma hora"), "".join(g), rodape(frase, 4), gap=24)
        return section(n, "O curso em 9 encontros",
                       "Ementa v3.0: 9 encontros de 60 minutos. Encontros 1 e 2 são a base de toda a Corretora; do 3 ao 9, a formação do closer.",
                       inner, "Ementa do curso · v3.0")
    return _t


# ================================================================ versão final da capa, aberturas e trilha (03/10/2026, tarde)

def capa(eyebrow, titulo, sub, icones_=None, notas="", data="Treinamento interno · outubro de 2026"):
    """Capa A — marca em destaque: fundo marinho, logo grande, título médio, círculos ciano discretos."""
    def _c(n):
        circ = "".join(f'<circle cx="1660" cy="900" r="{r}" fill="none" stroke="{C}" stroke-opacity="{op}" stroke-width="2"/>'
                       for r, op in [(200, .5), (310, .3), (420, .18), (530, .1), (640, .06)])
        t = rich(titulo).replace(chr(10), "<br>")
        inner = (f'<svg viewBox="0 0 1920 1080" width="1920" height="1080" style="position:absolute;inset:0" aria-hidden="true">{circ}</svg>'
                 f'<img src="{LOGO_BRANCA}" alt="{LOGO_ALT}" data-r="" data-d="1" style="position:absolute;left:140px;top:140px;height:150px;width:auto"/>'
                 '<div style="position:absolute;left:140px;top:440px;width:1300px;display:flex;flex-direction:column;gap:0">'
                 f'<div data-r="" data-d="2" style="width:120px;height:5px;background:{C};margin-bottom:40px"></div>'
                 f'<h1 data-r="" data-d="2" style="margin:0;font-family:{TITLE};font-weight:600;font-size:68px;line-height:1.15;letter-spacing:-0.01em;color:#FFFFFF">{t}</h1>'
                 f'<p data-r="" data-d="3" style="margin:30px 0 0;font-family:{TITLE};font-weight:500;font-size:40px;color:{C}">{rich(sub)}</p></div>'
                 f'<span data-r="" data-d="4" style="position:absolute;left:140px;bottom:90px;font-size:22px;letter-spacing:0.1em;text-transform:uppercase;color:#7F919D">{data}</span>')
        return (f'<section data-label="Capa" data-speaker-notes="{attr(notas)}" style="position:relative;background:{DARK};color:#FFFFFF;font-family:Inter,sans-serif">'
                f'{inner}</section>\n')
    return _c


def secao(n, num, title, apoio, notes, ic=None):
    """Abertura de parte, simples: marinho liso, número e título."""
    inner = ('<div style="display:flex;align-items:baseline;gap:56px">'
             f'<span data-r="" data-d="1" style="font-family:{TITLE};font-size:110px;font-weight:600;line-height:1;color:{C}">{num}</span>'
             '<div style="display:flex;flex-direction:column;gap:18px">'
             f'<h2 data-r="" data-d="2" style="margin:0;font-family:{TITLE};font-weight:600;font-size:76px;line-height:1.05;letter-spacing:-0.01em;color:#FFFFFF">{rich(title)}</h2>'
             f'<p data-r="" data-d="3" style="margin:0;font-size:32px;color:#9FB0BA">{rich(apoio)}</p></div></div>')
    return section(n, f"Parte {num} · {title}", notes, inner, "", variant="secao")


GERAIS_LONGO = ["Por que existimos?", "Com o que o cliente investe?", "Por que montamos a carteira assim?", "Como atendemos o nosso cliente?", "Como entregamos?"]
EXTENSO = {4: "Quatro", 5: "Cinco", 6: "Seis"}


def trilha(idx, frase):
    """Trilha do Ciclo Básico: os 6 encontros para toda a Corretora (o Ciclo Avançado, por área, vem depois)."""
    def _t(n):
        cards = []
        for i, nome in enumerate(GERAIS_LONGO):
            on = i == idx
            cards.append(f'<div data-r="" data-d="{min(i+2,10)}" style="background:{DARK if on else CARD};{"" if on else SOMBRA};border-top:4px solid {C if on else INK};'
                         f'padding:26px 24px;display:flex;flex-direction:column;gap:16px;min-height:250px;box-sizing:border-box">'
                         f'<div style="display:flex;justify-content:space-between;align-items:center">'
                         f'<span style="font-family:{TITLE};font-size:60px;font-weight:600;line-height:1;color:{C if on else INK}">{i+1}</span>'
                         + (f'<span style="background:{C};color:#FFFFFF;font-size:16px;font-weight:700;letter-spacing:0.1em;padding:6px 12px">HOJE</span>' if on else "")
                         + f'</div><span style="font-family:{TITLE};font-size:27px;font-weight:600;line-height:1.25;color:{"#FFFFFF" if on else INK}">{nome}</span></div>')
        seta = f'<div style="display:flex;align-items:center;justify-content:center">{icon("seta", 26, cor=MUTED)}</div>'
        cols = " 26px ".join(["1fr"] * len(cards))
        corpo = f'<div style="display:grid;grid-template-columns:{cols};gap:8px;align-items:stretch">' + seta.join(cards) + '</div>'
        inner = stack(heading("O Ciclo Básico", f"{EXTENSO[len(GERAIS_LONGO)]} encontros de uma hora, para toda a Corretora"), corpo,
                      rodape("Depois do Ciclo Básico, o **Ciclo Avançado** de cada área: Estratégia e Risco, Estratégia Patrimonial, Back-office e Tecnologia."), rodape(frase, 7), gap=36)
        return section(n, f"O Ciclo Básico em {len(GERAIS_LONGO)} encontros",
                       "Decisão do Thiago (03/10/2026): Ciclo Básico para todos (o que cada um faz, por que faz e como é o processo de cada área), de 4 a 6 encontros de 1 hora; o aprofundamento vai em PDF e HTML. Ciclo Avançado por área.",
                       inner, f"Ciclo Básico da VMB Invest Corretora · {len(GERAIS_LONGO)} encontros")
    return _t


def na_sua_funcao(itens, fonte="Ciclo Básico · VMB Invest Corretora"):
    """O que muda no trabalho de cada função. itens = [(ícone, função, texto)]"""
    def _f(n):
        cels = "".join(
            f'<div data-r="" data-d="{i+2}" style="background:{CARD};{SOMBRA};border-top:4px solid {C if i < 2 else INK};padding:30px 28px;display:flex;flex-direction:column;gap:18px">'
            f'{icon(ic, 48, d=i+2, cor=CD if i < 2 else INK)}'
            f'<span style="font-family:{TITLE};font-size:28px;font-weight:700;line-height:1.2;color:{INK}">{rich(f)}</span>'
            f'<span style="font-size:26px;line-height:1.42;color:{BODY}">{rich(t)}</span></div>' for i, (ic, f, t) in enumerate(itens))
        inner = stack(heading("Na sua função", "O que muda no seu trabalho amanhã"),
                      f'<div style="display:grid;grid-template-columns:repeat({len(itens)},minmax(0,1fr));gap:22px">{cels}</div>', gap=36)
        return section(n, "Na sua função", "O que a aula muda para cada função da Corretora.", inner, fonte)
    return _f


def quem_fundamenta(eyebrow, titulo, autores, pergunta, resposta, fonte, rotulo="Quem fundamenta", rot_q="Se questionarem"):
    """Slide "quem fundamenta": os autores bem explicados (quem foi, o que mostrou, onde aparece no nosso processo)
    e a resposta pronta ao questionamento. autores = [(nome, ano, obra, selo, quem, mostrou, processo)]"""
    def _c(n):
        cards = []
        for i, (nome, ano, obra, selo, quem, mostrou, processo) in enumerate(autores):
            linha = lambda rot, txt, acc=False: (f'<div style="display:flex;flex-direction:column;gap:4px">{label(rot, CD if acc else MUTED)}'
                                                 f'<span style="font-size:23px;line-height:1.38;color:{INK if acc else BODY}">{rich(txt)}</span></div>')
            cards.append(f'<div data-r="" data-d="{i+2}" style="background:{CARD};{SOMBRA};border-top:4px solid {INK};padding:20px 26px;display:flex;flex-direction:column;gap:10px">'
                         f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px">'
                         f'<span style="font-family:{TITLE};font-size:30px;font-weight:700;line-height:1.15;color:{INK}">{nome}</span>'
                         f'<span style="font-family:{TITLE};font-size:30px;font-weight:600;color:{CD}">{ano}</span></div>'
                         f'<div style="display:flex;gap:14px;align-items:center;flex-wrap:wrap">'
                         f'<span style="background:{CL};color:{CD};font-size:16px;font-weight:700;letter-spacing:0.08em;padding:4px 10px">{selo}</span>'
                         f'<span style="font-size:20px;line-height:1.3;color:{MUTED}">{rich(obra)}</span></div>'
                         + linha("Quem foi", quem) + linha("O que mostrou", mostrou) + linha("No nosso processo", processo, True) + '</div>')
        resp = (f'<div data-r="" data-d="5" style="background:{DARK};border-left:6px solid {C};padding:22px 32px;display:grid;grid-template-columns:400px minmax(0,1fr);gap:34px;align-items:center">'
                f'<div style="display:flex;flex-direction:column;gap:8px">{label(rot_q, C)}'
                f'<span style="font-family:{TITLE};font-size:26px;font-weight:600;line-height:1.3;color:#FFFFFF">“{pergunta}”</span></div>'
                f'<div style="display:flex;flex-direction:column;gap:8px">{label("Responda com a fonte", C)}'
                f'<span style="font-size:24px;line-height:1.42;color:#C9D4DA">{rich(resposta).replace(f"color:{INK}", "color:#FFFFFF")}</span></div></div>')
        inner = stack(heading(eyebrow, titulo, 44),
                      f'<div style="display:grid;grid-template-columns:repeat({len(autores)},minmax(0,1fr));gap:24px">{"".join(cards)}</div>', resp, gap=16)
        return section(n, rotulo, "Autores amplamente aceitos no mercado: quem foram, o que mostraram, onde aparecem no nosso processo — e a resposta pronta ao questionamento.", inner, fonte)
    return _c


# ---------------------------------------------------------------- deck
CSS = """
html, body { margin:0; padding:0; background:#DDE3E7; height:100%; overflow:hidden; }
.viewport { position:fixed; inset:0; overflow:hidden; background:#DDE3E7; }
.deck { position:absolute; left:50%; top:50%; width:1920px; height:1080px; transform-origin:center center; }
/* troca de slide sem piscar (14/11/2026, "sempre pisca quando troco de slide"): o slide novo aparece por cima do anterior, que fica
   inteiro embaixo até o fim da troca; sem deslize lateral. Antes os dois ficavam meio transparentes e o fundo claro aparecia no meio.
   Ao abrir direto num slide do meio (#n), a capa não fica embaixo: o go() só marca como "saindo" o slide que estava na tela. */
.deck > section { position:absolute; inset:0; width:1920px; height:1080px; visibility:hidden; overflow:hidden; box-sizing:border-box;
  opacity:0; transform:none; transition:opacity 420ms ease, visibility 0s linear 480ms; }
.deck > section[data-deck-active] { visibility:visible; opacity:1; transition-delay:0s; z-index:2; }
.deck > section[data-deck-leaving] { visibility:visible; opacity:1; transition:none; z-index:1; }
@keyframes up { from { opacity:0; transform:translateY(18px); } to { opacity:1; transform:none; } }
@keyframes pop { from { opacity:0; transform:scale(.86); } to { opacity:1; transform:none; } }
section[data-deck-active] [data-r] { animation: up 520ms cubic-bezier(.2,.7,.3,1) both; }
section[data-deck-active] [data-pop] { animation: pop 520ms cubic-bezier(.2,.7,.3,1) both; }
section[data-deck-leaving] [data-r] { animation: up 520ms cubic-bezier(.2,.7,.3,1) both; }
section[data-deck-leaving] [data-pop] { animation: pop 520ms cubic-bezier(.2,.7,.3,1) both; }
""" + "".join(f'section[data-deck-active] [data-d="{k}"] {{ animation-delay:{120 + (k-1)*110}ms; }}\n' for k in range(1, 11)) + """
.hud { position:fixed; right:16px; bottom:14px; display:flex; align-items:center; gap:6px; font:500 14px Inter, sans-serif; color:#16232F;
       background:rgba(255,255,255,0.9); border:1px solid #DCE3E8; padding:4px; opacity:0.4; transition:opacity 200ms; }
.hud:hover, .hud:focus-within { opacity:1; }
.hud.quieto:not(:hover):not(:focus-within) { opacity:0; }
.hud button { all:unset; cursor:pointer; padding:6px 12px; }
.hud button:hover { background:#E3F6FA; }
.hud button:focus-visible { outline:2px solid #12B6D3; }
.hud .count { padding:0 8px; font-variant-numeric:tabular-nums; min-width:64px; text-align:center; }
@media (prefers-reduced-motion: reduce) { .deck * { animation:none !important; } .deck > section { transition:none !important; transform:none !important; } }
/* animações internas (01/11/2026): até 2 por slide — o desenho entra inteiro ao abrir o slide; o recado (data-passo) entra no 1º clique */
@keyframes an-fade { from { opacity:0; } }
@keyframes an-up { from { opacity:0; transform:translateY(10px); } }
@keyframes an-gx { from { transform:scaleX(0); } }
@keyframes an-gy { from { transform:scaleY(0); } }
@keyframes an-pop { from { opacity:0; transform:scale(.2); } }
@keyframes an-draw { to { stroke-dashoffset:0; } }
section[data-deck-active] [data-passo]:not([data-mostra]) { opacity:0 !important; animation:none !important; }
section[data-deck-active] [data-passo][data-mostra] { animation:up 560ms cubic-bezier(.2,.7,.3,1) both !important; animation-delay:0ms !important; }
@page { size:1920px 1080px; margin:0; }
@media print {
  html, body { height:auto; overflow:visible; background:#F7F9FA; }
  .viewport { position:static; display:block; }
  .deck { position:static; transform:none !important; width:1920px; height:auto; }
  .deck > section { position:relative; visibility:visible; opacity:1 !important; transform:none !important; transition:none !important; page-break-after:always; break-after:page; }
  .deck * { animation:none !important; }
  .deck [data-passo] { opacity:1 !important; }
  .deck svg * { stroke-dashoffset:0 !important; }
  .hud { display:none !important; }
  * { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
}
"""

JS = """
(function () {
  var deck = document.getElementById('deck');
  var slides = Array.prototype.slice.call(deck.querySelectorAll(':scope > section'));
  var count = document.getElementById('count'); var i = 0;
  Array.prototype.forEach.call(deck.querySelectorAll('[data-passo]'), function (p) {   // 01/11/2026: o recado já está na tela, parado — sem clique e sem animação
    p.removeAttribute('data-passo'); p.removeAttribute('data-r'); p.style.animation = 'none'; });
  function fit() { var s = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
    deck.style.transform = 'translate(-50%, -50%) scale(' + s + ')'; }
  var timer = null;
  var ESTATICO = /static/.test(location.search), CALMO = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var FORA = 'defs,clipPath,mask,linearGradient,radialGradient,marker,pattern,symbol';
  if (ESTATICO) { var st0 = document.createElement('style'); st0.textContent = '.deck *{animation:none!important}'; document.head.appendChild(st0); }   // foto: tudo no estado final
  var RECEITA = {   // 01/11/2026: a animação de cada desenho, escolhida slide a slide (data-anima no desenho)
    varre: [{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' }],      // fluxo, linha do tempo, gráfico: da esquerda para a direita
    cresce: [{ clipPath: 'inset(100% 0 0 0)' }, { clipPath: 'inset(0 0 0 0)' }],     // pirâmide, escada, barras em pé: de baixo para cima
    desce: [{ clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0 0)' }],      // funil: de cima para baixo
    abre: [{ opacity: 0, transform: 'scale(.82)' }, { opacity: 1, transform: 'scale(1)' }]   // em volta de um centro: abre do meio
  };
  // 02/11/2026: montagens por etapas, lidas do próprio desenho ("tudo começa na R1, sai a seta, nasce a proteção — devagar")
  function caixa(e, S, k) { var r = e.getBoundingClientRect(); return { x: (r.left - S.left) * k, y: (r.top - S.top) * k, w: r.width * k, h: r.height * k }; }
  function pecas(svg) { var out = [];
    (function anda(no) { Array.prototype.forEach.call(no.children, function (c) { var t = c.tagName.toLowerCase();
      if (t === 'style' || t === 'defs' || t === 'title' || t === 'clippath' || t === 'lineargradient') return;
      if (t === 'g' && !c.getAttribute('transform') && c.children.length) anda(c); else out.push(c); }); })(svg);
    return out; }
  function entra(e, atraso, dur, de) {   // a peça aparece; quem tem transform próprio (ícones) só esmaece
    var k = e.getAttribute('transform') ? [{ opacity: 0 }, { opacity: 1 }] : [{ opacity: 0, transform: de || 'scale(.7)' }, { opacity: 1, transform: 'none' }];
    if (!e.getAttribute('transform')) { e.style.transformBox = 'fill-box'; e.style.transformOrigin = 'center'; }
    return e.animate(k, { duration: dur, delay: atraso, easing: 'cubic-bezier(.2,.8,.25,1)', fill: 'both' }); }
  function traco(e) { var t = e.tagName.toLowerCase(), cs = getComputedStyle(e);
    return (t === 'path' || t === 'line' || t === 'polyline') && cs.stroke !== 'none' && (cs.fill === 'none' || t === 'line' || t === 'polyline'); }
  function montagem(svg, tipo, base) {
    var S = svg.getBoundingClientRect(); if (!S.width) return [];
    var vb = svg.viewBox && svg.viewBox.baseVal, VW = (vb && vb.width) || S.width, VH = (vb && vb.height) || S.height, k = VW / S.width;
    var P = pecas(svg).map(function (e) { var b = caixa(e, S, k); return { e: e, b: b, cx: b.x + b.w / 2, cy: b.y + b.h / 2 }; })
      .filter(function (p) { return p.b.w > 0 || p.b.h > 0; });
    var an = [], t0 = base * 1000, fim = t0;
    var fundo = P.filter(function (p) { return !traco(p.e) && !(tipo === 'linhas' && p.e.tagName.toLowerCase() === 'polygon') && (p.b.w > VW * .55 || p.b.h > VH * .85); });   // o fundo: formas cheias grandes (linha de gráfico e área sob a linha, não)
    fundo.forEach(function (p) { an.push(entra(p.e, t0, 500, 'none')); });
    P = P.filter(function (p) { return fundo.indexOf(p) < 0; });
    if (tipo === 'passo') {   // da esquerda para a direita, coluna por coluna; a seta se desenha antes da coluna seguinte
      var setas = P.filter(function (p) { return traco(p.e) && p.b.w > 90 && p.b.w > p.b.h; }), resto = P.filter(function (p) { return setas.indexOf(p) < 0; });
      resto.sort(function (a, b) { return a.b.x - b.b.x; });
      var col = []; resto.forEach(function (p) { var c = col[col.length - 1];
        if (c && p.b.x <= c.dir + 8) { c.p.push(p); c.dir = Math.max(c.dir, p.b.x + p.b.w); } else col.push({ esq: p.b.x, dir: p.b.x + p.b.w, p: [p] }); });
      var passo = Math.min(1300, 7000 / Math.max(1, col.length));
      col.forEach(function (c, i) { c.t = t0 + 300 + i * passo; c.p.forEach(function (p) { an.push(entra(p.e, c.t, 700)); }); fim = c.t + 700; });
      setas.forEach(function (p) { var antes = null; col.forEach(function (c) { if (c.dir <= p.b.x + 30) antes = c; });
        var t = antes ? antes.t + 550 : t0; an.push(p.e.animate([{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' }], { duration: Math.min(800, passo * .6), delay: t, easing: 'ease-in-out', fill: 'both' })); });
    } else if (tipo === 'centro') {   // o centro primeiro; depois cada item, um por um, saindo dele
      var hub = null; P.forEach(function (p) { var t = p.e.tagName.toLowerCase(); if ((t === 'circle' || t === 'ellipse') && (!hub || p.b.w > hub.b.w)) hub = p; });
      if (!hub) return an;
      var hx = hub.cx, hy = hub.cy, hr = hub.b.w / 2 + 6;
      var meio = P.filter(function (p) { return Math.abs(p.cx - hx) < hr && Math.abs(p.cy - hy) < hr; });
      meio.forEach(function (p) { an.push(entra(p.e, t0 + 200, 700)); });
      var sat = P.filter(function (p) { return meio.indexOf(p) < 0; }).map(function (p) {
        var x = traco(p.e) ? (Math.abs(p.b.x - hx) > Math.abs(p.b.x + p.b.w - hx) ? p.b.x : p.b.x + p.b.w) : p.cx;
        var y = traco(p.e) ? (Math.abs(p.b.y - hy) > Math.abs(p.b.y + p.b.h - hy) ? p.b.y : p.b.y + p.b.h) : p.cy;
        p.a = (Math.atan2(y - hy, x - hx) * 180 / Math.PI + 450) % 360; return p; }).sort(function (a, b) { return a.a - b.a; });
      var gr = []; sat.forEach(function (p) { var g = gr[gr.length - 1]; if (g && p.a - g.fim < 14) { g.p.push(p); g.fim = p.a; } else gr.push({ fim: p.a, p: [p] }); });
      var pc = Math.min(1000, 6000 / Math.max(1, gr.length));
      gr.forEach(function (g, i) { var t = t0 + 1200 + i * pc; g.p.forEach(function (p) {
        var dx = (hx - p.cx) * .4, dy = (hy - p.cy) * .4; an.push(entra(p.e, t, 800, 'translate(' + dx.toFixed(0) + 'px,' + dy.toFixed(0) + 'px) scale(.6)')); }); fim = t + 800; });
    } else if (tipo === 'linhas') {   // o gráfico primeiro; depois as linhas, uma por vez, devagar
      var L = P.filter(function (p) { return traco(p.e) && p.e.tagName.toLowerCase() !== 'line' && p.b.w > VW * .25 && getComputedStyle(p.e).strokeDasharray === 'none'; });
      var A = P.filter(function (p) { return p.e.tagName.toLowerCase() === 'polygon' && p.b.w > VW * .25; });
      P.filter(function (p) { return L.indexOf(p) < 0 && A.indexOf(p) < 0; }).forEach(function (p) { an.push(entra(p.e, t0, 600, 'none')); });
      L.forEach(function (p, i) { var t = t0 + 900 + i * 2600, c = p.e.getTotalLength ? p.e.getTotalLength() : 3000;   // o comprimento de verdade
        an.push(p.e.animate([{ strokeDasharray: c + 'px', strokeDashoffset: c + 'px' }, { strokeDasharray: c + 'px', strokeDashoffset: '0px' }], { duration: 2300, delay: t, easing: 'ease-in-out', fill: 'both' })); fim = t + 2300; });
      A.forEach(function (p) { an.push(p.e.animate([{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' }], { duration: 2300, delay: t0 + 900, easing: 'ease-in-out', fill: 'both' })); });
    } else if (tipo === 'barras') {   // cada barra cresce na sua vez; o rótulo vem com ela
      var B = P.filter(function (p) { var t = p.e.tagName.toLowerCase(); return (t === 'rect' || t === 'path' && !traco(p.e)) && p.b.w >= 6 && p.b.h >= 6; });
      var pe = B.filter(function (p) { return p.b.h > p.b.w; }).length >= B.length / 2;
      B.sort(function (a, b) { return pe ? a.b.x - b.b.x : a.b.y - b.b.y; });
      var pb = Math.min(550, 4500 / Math.max(1, B.length)), quando = new Map();
      B.forEach(function (p, i) { var t = t0 + 300 + i * pb; quando.set(p, t); fim = t + 700;
        an.push(p.e.animate(pe ? [{ clipPath: 'inset(100% 0 0 0)' }, { clipPath: 'inset(0 0 0 0)' }] : [{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' }], { duration: 700, delay: t, easing: 'cubic-bezier(.2,.8,.25,1)', fill: 'both' })); });
      P.filter(function (p) { return B.indexOf(p) < 0; }).forEach(function (p) {
        var perto = null, d = 1e9; B.forEach(function (b) { var dd = Math.hypot(b.cx - p.cx, b.cy - p.cy); if (dd < d) { d = dd; perto = b; } });
        var t = perto && d < 170 ? quando.get(perto) + 400 : t0; an.push(entra(p.e, t, 500, 'none')); });
    }
    svg._fim = fim; return an;
  }
  function orbitaViva(svg, sec) {   // 02/11/2026: as áreas giram em volta do cliente, muito devagar; o nome some quando cruza outra
    if (svg._viva) return; svg._viva = true;
    var cx = +svg.getAttribute('data-cx'), cy = +svg.getAttribute('data-cy'), hub = +svg.getAttribute('data-hub') || 0;
    var vb = svg.viewBox.baseVal, P = Array.prototype.slice.call(svg.querySelectorAll('.ob-p')), R = Array.prototype.slice.call(svg.querySelectorAll('.ob-rot'));
    var est = P.map(function (p, i) { var rot = R[i], tx = rot.querySelectorAll('text');
      return { p: p, rot: rot, tx: tx, rx: +p.getAttribute('data-rx'), ry: +p.getAttribute('data-ry'), a: +p.getAttribute('data-a'), v: +p.getAttribute('data-v'), r: +p.getAttribute('data-raio') }; });
    var antes = null;
    function quadro(ts) {
      if (!sec.hasAttribute('data-deck-active')) { svg._viva = false; return; }
      var dt = antes === null ? 0 : Math.min(.1, (ts - antes) / 1000); antes = ts;
      est.forEach(function (s) { s.a = (s.a + s.v * dt) % 360; var r = s.a * Math.PI / 180;
        s.x = cx + s.rx * Math.cos(r); s.y = cy + s.ry * Math.sin(r);
        s.p.setAttribute('transform', 'translate(' + s.x.toFixed(1) + ' ' + s.y.toFixed(1) + ')');
        s.rot.setAttribute('transform', 'translate(' + s.x.toFixed(1) + ' ' + s.y.toFixed(1) + ')');
        function poe(dir) { var dx = dir ? s.r + 14 : -s.r - 14;
          for (var j = 0; j < s.tx.length; j++) { s.tx[j].setAttribute('x', dx); s.tx[j].setAttribute('y', j ? 22 : -4); s.tx[j].setAttribute('text-anchor', dir ? 'start' : 'end'); }
          var b = s.rot.getBBox(); s.box = { x: s.x + b.x - 6, y: s.y + b.y - 4, w: b.width + 12, h: b.height + 8 }; }
        poe(s.x >= cx);                                 // o nome do lado de fora; perto da borda, passa para dentro
        if (s.box.x < vb.x || s.box.x + s.box.w > vb.x + vb.width) poe(s.x < cx); });
      function toca(a, b) { return a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h; }
      function bola(x, y, r) { return { x: x - r, y: y - r, w: 2 * r, h: 2 * r }; }
      est.forEach(function (s, i) { var cruza = s.box.x < vb.x || s.box.x + s.box.w > vb.x + vb.width || s.box.y < vb.y || s.box.y + s.box.h > vb.y + vb.height || toca(s.box, bola(cx, cy, hub));
        est.forEach(function (o, j) { if (i !== j && (toca(s.box, bola(o.x, o.y, o.r + 8)) || toca(s.box, o.box))) cruza = true; });
        s.rot.style.opacity = cruza ? 0 : 1; });
      requestAnimationFrame(quadro);
    }
    requestAnimationFrame(quadro);
  }
  function receita(el, base) {   // 1ª animação: o desenho entra do seu jeito; 2ª (opcional, "destaque"): o ponto ciano pulsa uma vez
    var r = (el.getAttribute('data-anima') || '').split(' '), k = RECEITA[r[0]];
    (el._an || []).forEach(function (a) { a.cancel(); });
    if (r[0] === 'um-a-um') {   // cartões e blocos em HTML: um por vez, da esquerda para a direita (02/11/2026)
      el._an = Array.prototype.map.call(el.children, function (f, i) {
        return f.animate([{ opacity: 0, transform: 'translateY(26px)' }, { opacity: 1, transform: 'none' }], { duration: 700, delay: base * 1000 + 400 + i * 1000, easing: 'cubic-bezier(.2,.8,.25,1)', fill: 'both' }); });
      return;
    }
    if (['passo', 'centro', 'linhas', 'barras'].indexOf(r[0]) >= 0) {
      var an0 = montagem(el, r[0], base), fimm = el._fim || base * 1000;
      if (r.indexOf('destaque') >= 0) Array.prototype.forEach.call(el.querySelectorAll('circle'), function (c) {
        if ((c.getAttribute('fill') || '').toLowerCase() !== '#12b6d3' || +c.getAttribute('r') < 18) return;
        an0.push(c.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.18)' }, { transform: 'scale(1)' }], { duration: 800, delay: fimm + 300, easing: 'ease-in-out' })); });
      el._an = an0; return;
    }
    if (!k) return;
    var dur = r[0] === 'abre' ? 900 : 1300; if (r[0] === 'abre') el.style.transformOrigin = 'center';
    var an = [el.animate(k, { duration: dur, delay: base * 1000, easing: 'cubic-bezier(.45,0,.2,1)', fill: 'both' })];
    if (r.indexOf('destaque') >= 0) Array.prototype.forEach.call(el.querySelectorAll('circle'), function (c) {
      if ((c.getAttribute('fill') || '').toLowerCase() !== '#12b6d3' || +c.getAttribute('r') < 18) return;
      c.style.transformBox = 'fill-box'; c.style.transformOrigin = 'center';
      an.push(c.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.18)' }, { transform: 'scale(1)' }], { duration: 800, delay: base * 1000 + dur + 100, easing: 'ease-in-out' }));
    });
    el._an = an;
  }
  function conta(e, atraso) {   // o número grande conta do zero até o valor
    var fim = e.getAttribute('data-final') || e.textContent; e.setAttribute('data-final', fim);
    var m = fim.match(/^([^0-9]*)([0-9]{1,3}(?:\\.[0-9]{3})+|[0-9]+)(,[0-9]+)?([^0-9]*)$/); if (!m) return;
    var mil = m[2].indexOf('.') >= 0, dec = m[3] ? m[3].length - 1 : 0, alvo = parseFloat(m[2].replace(/\\./g, '') + (m[3] ? '.' + m[3].slice(1) : ''));
    function fmt(v) { var s = v.toFixed(dec).split('.'); var int = s[0]; if (mil) int = int.replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.'); return m[1] + int + (dec ? ',' + s[1] : '') + m[4]; }
    e.textContent = fmt(0); var t0 = null, dur = 900;
    setTimeout(function () { function passo(ts) { if (t0 === null) t0 = ts; var x = Math.min(1, (ts - t0) / dur), y = 1 - Math.pow(1 - x, 3);
      e.textContent = x < 1 ? fmt(alvo * y) : fim; if (x < 1) requestAnimationFrame(passo); } requestAnimationFrame(passo); }, atraso * 1000);
  }
  function anima(sec) {   // regra de 01/11/2026: até 2 animações por slide. O desenho entra inteiro, de uma vez (os números contam junto); o recado não anima
    var base = sec.hasAttribute('data-morph-slide') ? 0.45 : 0.25;
    Array.prototype.forEach.call(sec.querySelectorAll('[data-anima]'), function (el) { receita(el, base); });
    Array.prototype.forEach.call(sec.querySelectorAll('[data-anima="orbita-viva"]'), function (el) { orbitaViva(el, sec); });
    Array.prototype.forEach.call(sec.querySelectorAll('main svg'), function (svg) {
      try {
        var r = svg.getBoundingClientRect(); if (r.width < 160 || r.height < 90) return;
        if (svg.parentElement && svg.parentElement.closest('[data-r],[data-pop]')) return;   // já entra junto com o bloco
        if (svg.hasAttribute('data-anima')) return;   // desenho com animação própria (o ecossistema)
        svg.style.animation = 'none'; void svg.getBoundingClientRect();
        svg.style.animation = 'an-up .7s cubic-bezier(.2,.7,.3,1) ' + base + 's both';
        Array.prototype.forEach.call(svg.querySelectorAll('text'), function (e) {
          if (!e.closest(FORA) && !e.childElementCount && parseFloat(getComputedStyle(e).fontSize) >= 28 && e.textContent.length <= 18) conta(e, base);
        });
      } catch (err) {}
    });
  }
  function prepara(sec, volta) {
    Array.prototype.forEach.call(sec.querySelectorAll('[data-d],[data-r],[data-pop]'), function (e) { e.style.animationDelay = '120ms'; });   // tudo entra junto: uma entrada só, sem cascata
    Array.prototype.forEach.call(sec.querySelectorAll('[data-passo]'), function (p) { if (volta || ESTATICO) p.setAttribute('data-mostra', ''); else p.removeAttribute('data-mostra'); });
    if (!ESTATICO && !CALMO) anima(sec);
  }
  function avanca() {   // o 1º clique mostra o recado; o seguinte passa de slide
    var falta = Array.prototype.filter.call(slides[i].querySelectorAll('[data-passo]'), function (p) { return !p.hasAttribute('data-mostra'); });
    if (falta.length && slides[i].hasAttribute('data-deck-active')) { falta.forEach(function (p) { p.setAttribute('data-mostra', ''); }); return; }
    var cc = slides[i].querySelector('.capa-circ');   // a capa da Plataforma: no clique, os círculos piscam e só então a tela troca (02/11/2026)
    if (cc && !ESTATICO && !CALMO && slides[i].hasAttribute('data-deck-active')) {
      if (saindo) { clearTimeout(saindo); saindo = null; go(i + 1); return; }
      var de = i; cc.removeAttribute('data-sai'); void cc.getBoundingClientRect(); cc.setAttribute('data-sai', '');
      saindo = setTimeout(function () { saindo = null; if (i === de) go(i + 1); setTimeout(function () { cc.removeAttribute('data-sai'); }, 700); }, 1300); return; }
    go(i + 1);
  }
  var saindo = null;
  window.addEventListener('beforeprint', function () { document.getAnimations().forEach(function (a) { try { a.finish(); } catch (e) {} }); Array.prototype.forEach.call(document.querySelectorAll('[data-final]'), function (e) { e.textContent = e.getAttribute('data-final'); }); });
  function go(n) { n = Math.max(0, Math.min(slides.length - 1, n)); if (n === i && slides[i].hasAttribute('data-deck-active')) return;
    var volta = n < i;
    deck.setAttribute('data-dir', n < i ? 'back' : 'fwd');
    var old = slides[i]; slides.forEach(function (s) { s.removeAttribute('data-deck-leaving'); });
    if (n !== i && old.hasAttribute('data-deck-active')) { old.removeAttribute('data-deck-active'); old.setAttribute('data-deck-leaving', '');
      clearTimeout(timer); timer = setTimeout(function () { old.removeAttribute('data-deck-leaving'); }, 520); }
    i = n; var el = slides[i]; void el.offsetWidth; prepara(el, volta); el.setAttribute('data-deck-active', ''); count.textContent = (i + 1) + ' / ' + slides.length;
    var notas = document.getElementById('notes'); if (notas) notas.textContent = el.getAttribute('data-speaker-notes') || '';
    try { history.replaceState(null, '', '#' + (i + 1)); } catch (e) {} }
  var start = parseInt((location.hash || '').slice(1), 10);
  go(isNaN(start) ? 0 : start - 1); fit(); window.addEventListener('resize', fit);
  document.getElementById('prev').onclick = function () { go(i - 1); };
  document.getElementById('next').onclick = function () { avanca(); };
  var pdfBtn = document.getElementById('pdfBtn'); if (pdfBtn) pdfBtn.onclick = function () { window.print(); };
  var notesBtn = document.getElementById('notesBtn'), notasBox = document.getElementById('notes');   // os decks da Sucessão têm notas do apresentador
  if (notesBtn && notasBox) notesBtn.onclick = function () { notasBox.hidden = !notasBox.hidden; };
  var fsBtn = document.getElementById('fsBtn');
  if (fsBtn) fsBtn.onclick = function () { try { var r = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    if (r && r.catch) r.catch(function () {}); } catch (e) {} };
  var hud = document.querySelector('.hud'), tq = null;
  function acorda() { if (!hud) return; hud.classList.remove('quieto'); clearTimeout(tq); tq = setTimeout(function () { hud.classList.add('quieto'); }, 2500); }
  document.addEventListener('mousemove', acorda); document.addEventListener('touchstart', acorda); acorda();
  document.addEventListener('keydown', function (e) {
    if ((e.key === 'f' || e.key === 'F') && fsBtn) { fsBtn.click(); return; }
    if (['ArrowRight', 'PageDown', ' ', 'Enter'].indexOf(e.key) >= 0) { e.preventDefault(); avanca(); }
    else if (['ArrowLeft', 'PageUp', 'Backspace'].indexOf(e.key) >= 0) { e.preventDefault(); go(i - 1); }
    else if (e.key === 'Home') go(0); else if (e.key === 'End') go(slides.length - 1);
    else if ((e.key === 'n' || e.key === 'N') && notasBox) notasBox.hidden = !notasBox.hidden; });
  var x0 = null;
  document.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  document.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 40) { if (dx < 0) avanca(); else go(i - 1); } x0 = null; });
  window.addEventListener('beforeprint', function () { slides.forEach(function (s) { s.removeAttribute('data-deck-active'); }); });
  window.addEventListener('afterprint', function () { slides[i].setAttribute('data-deck-active', ''); });
})();
"""


class Deck:
    def __init__(self, titulo, left):
        CFG["left"], CFG["titulo"] = left, titulo
        self.titulo, self.n, self.S = titulo, 0, []

    def add(self, fn, *a, **k):
        self.n += 1
        self.S.append(fn(self.n, *a, **k))

    def save(self, path):
        page = (f'<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8"><title>{html.escape(self.titulo)}</title>\n'
                '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap">\n'
                f'<style>{CSS}</style></head><body>\n<div class="viewport"><div class="deck" id="deck">\n' + "\n".join(self.S) +
                '</div></div>\n<nav class="hud" aria-label="Navegação dos slides"><button id="prev" type="button" aria-label="Slide anterior">‹</button>'
                '<span class="count" id="count">1 / 1</span><button id="next" type="button" aria-label="Próximo slide">›</button>'
                '<button id="fsBtn" type="button" aria-label="Tela cheia">Tela cheia</button>'
                f'<button id="pdfBtn" type="button" aria-label="Imprimir ou salvar em PDF">PDF</button></nav>\n<script>{JS}</script></body></html>\n')
        pathlib.Path(path).write_text(page, encoding="utf-8")
        return self.n


CHROME = next((c for c in [__import__("os").environ.get("CHROME", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                          __import__("shutil").which("google-chrome") or "", __import__("shutil").which("chromium") or "",
                          __import__("shutil").which("chromium-browser") or ""] if c and __import__("os").path.exists(c)), "google-chrome")  # kit: acha o Chrome em Mac e Linux


def gerar_pdf(html_path, pdf_path):
    html_path, pdf_path = pathlib.Path(html_path).resolve(), pathlib.Path(pdf_path).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        origem, destino = pathlib.Path(tmp) / "deck.html", pathlib.Path(tmp) / "deck.pdf"
        shutil.copyfile(html_path, origem)
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-sandbox", "--use-mock-keychain", f"--user-data-dir={pathlib.Path(tmp) / 'perfil'}", "--virtual-time-budget=30000",
                        "--run-all-compositor-stages-before-draw", "--no-pdf-header-footer",
                        f"--print-to-pdf={destino}", origem.as_uri()], check=True, capture_output=True)
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(destino, pdf_path)
    return pdf_path.stat().st_size
