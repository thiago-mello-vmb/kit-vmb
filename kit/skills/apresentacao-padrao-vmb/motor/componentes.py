# -*- coding: utf-8 -*-
"""Componentes das palestras com foto e história, no padrão VMB aprovado em 01 e 14/11/2026.
Tirados do gerador da palestra "Eu tinha outros planos" (build_palestra.py e build_palestra_summer.py) e deixados genéricos.

Cada função devolve o que o Deck espera: uma função fn(n) que monta o <section> do slide n (use D.add ou D.add_morph),
ou um pedaço de HTML para pôr dentro de outro componente. Os tamanhos e as cores seguem referencias/DESIGN - palestra com fotos.md.

Antes de usar:
    usa_fotos("pasta/das/fotos")                     # de onde vêm as fotos (ou passe caminhos absolutos)
    define_jornada(["A escola", "O primeiro emprego", "Hoje"])   # os capítulos do marcador, em palavras simples (opcional)

Python 3.9: nada de barra invertida dentro de expressão de f-string."""
import io, base64, pathlib
from closerbase import *          # tokens (BG, INK, C, CD, CL, DARK...), section, heading, stack, grid, card, rodape, label, rich, attr, icon
from morph import imagem, mf, m

FOTOS = pathlib.Path(".")
JORNADA = []
TOM = ("#0B141A", "#2E5262", "#E4EFF3")  # o passado em tom marinho (duas cores)


def usa_fotos(pasta):
    global FOTOS
    FOTOS = pathlib.Path(pasta)


def define_jornada(capitulos):
    """Os capítulos do marcador da jornada, na ordem. Em palavras simples: nunca "o chamado", "a provação" (nomes do arco do herói)."""
    JORNADA[:] = list(capitulos)


def _arq(nome):
    p = pathlib.Path(nome)
    return p if p.is_absolute() else FOTOS / p


# ---------------------------------------------------------------- fotos
def _b64(nome, w, h, foco=(0.5, 0.5), borrar=(), tom=False, zoom=None, remendo=()):
    """Recorta a foto na proporção w:h em torno do foco (0 = esquerda/topo, 1 = direita/base) e grava em JPEG.
    borrar=((x0, y0, x1, y1),): borra telas com dados e marcas (em pixels da foto original).
    tom=True: o passado em tom marinho. zoom=(x0, y0, x1, y1) em frações: aproxima antes do recorte, para centrar o rosto.
    remendo=((x0, y0, x1, y1, dx),): cobre a área com a faixa da própria foto dx pixels à esquerda (tira um batente claro
    que, perto da borda escurecida, parece uma linha branca)."""
    from PIL import Image, ImageFilter, ImageOps
    im = ImageOps.exif_transpose(Image.open(_arq(nome))).convert("RGB")
    for x0, y0, x1, y1, dx in remendo:
        faixa = im.crop((x0 - dx, y0, x1 - dx, y1))
        mascara = Image.new("L", faixa.size, 255)
        borda = 10
        for i in range(borda):
            v = int(255 * (i + 1) / (borda + 1))
            for x in (i, faixa.width - 1 - i):
                mascara.paste(v, (x, 0, x + 1, faixa.height))
            mascara.paste(v, (0, faixa.height - 1 - i, faixa.width, faixa.height - i))
        im.paste(faixa, (x0, y0), mascara)
    for caixa in borrar:
        reg = im.crop(caixa)
        im.paste(reg.filter(ImageFilter.GaussianBlur(max(14, (caixa[2] - caixa[0]) // 14))), caixa[:2])
    if zoom:
        W, H = im.size
        im = im.crop((int(zoom[0] * W), int(zoom[1] * H), int(zoom[2] * W), int(zoom[3] * H)))
    W, H = im.size
    alvo = w / h
    if W / H > alvo:
        nw = int(H * alvo); x = int((W - nw) * foco[0]); im = im.crop((x, 0, x + nw, H))
    else:
        nh = int(W / alvo); y = int((H - nh) * foco[1]); im = im.crop((0, y, W, y + nh))
    tw, th = int(w * 1.3), int(h * 1.3)
    if im.width > tw:
        im = im.resize((tw, th), Image.LANCZOS)
    if tom:
        im = ImageOps.colorize(ImageOps.grayscale(im), black=TOM[0], mid=TOM[1], white=TOM[2])
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=80, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def _legenda_sobre(legenda):
    if not legenda:
        return "", ""
    grad = '<div style="position:absolute;inset:0;background:linear-gradient(to top, rgba(17,26,33,0.78) 0%, rgba(17,26,33,0) 26%)"></div>'
    cap = f'<span style="position:absolute;left:26px;right:26px;bottom:24px;font-size:20px;line-height:1.3;color:#FFFFFF">{legenda}</span>'
    return grad, cap


def foto(nome, w, h, legenda="", d=2, foco=(0.5, 0.5), borrar=(), escuro_=False):
    """Foto com legenda embaixo (19 px), para os slides de informação."""
    cap = (f'<figcaption style="font-size:19px;line-height:1.3;color:{"#9FB0BA" if escuro_ else MUTED}">{rich(legenda)}</figcaption>'
           if legenda else "")
    return (f'<figure data-r="" data-d="{d}" style="margin:0;display:flex;flex-direction:column;gap:10px;width:{w}px;flex:none">'
            f'<img src="{_b64(nome, w, h, foco, borrar)}" alt="{attr(legenda or str(nome))}" style="display:block;width:{w}px;height:{h}px;object-fit:cover"/>'
            f'{cap}</figure>')


def foto_cheia(nome, w, h=1080, legenda="", d=2, foco=(0.5, 0.5), borrar=(), tom=False, zoom=None):
    """Foto de ponta a ponta (cenas), com a legenda por cima e a aproximação lenta (mv-respira)."""
    grad, cap = _legenda_sobre(legenda)
    return (f'<div data-r="" data-d="{d}" style="position:relative;width:{w}px;height:{h}px;flex:none;overflow:hidden">'
            f'<img class="mv-respira" src="{_b64(nome, w, h, foco, borrar, tom, zoom)}" alt="{attr(legenda or str(nome))}" '
            f'style="display:block;width:{w}px;height:{h}px;object-fit:cover;transform-origin:{foco[0] * 100:g}% {foco[1] * 100:g}%"/>'
            f'{grad}{cap}</div>')


def foto_viva(nome, arq, w, h, legenda="", d=2, foco=(0.5, 0.5), zoom=None, tom=False):
    """Como foto_cheia, mas a foto é objeto do Morph: viaja para o slide vizinho que usar o mesmo nome (virada_foto, virada_quadro).
    O slide e o vizinho entram com D.add_morph. A foto que viaja não leva data-r nem mv-respira."""
    k = imagem(_arq(arq), larg=1920, zoom=zoom, tom=TOM if tom else None)
    grad, cap = _legenda_sobre(legenda)
    sobre = f'<div data-r="" data-d="{d}" style="position:absolute;inset:0;pointer-events:none">{grad}{cap}</div>' if legenda else ""
    return f'<div style="position:relative;width:{w}px;height:{h}px;flex:none">{mf(nome, k, 0, 0, w, h, foco)}{sobre}</div>'


# ---------------------------------------------------------------- texto
def escuro(t):
    """rich() para fundo escuro: negrito em branco, destaque (==...==) em ciano."""
    return rich(t).replace(f"color:{INK}", "color:#FFFFFF").replace(f"color:{CD};", f"color:{C};")


def paras(itens, escuro_=False, d0=3, fs=31):
    """Os parágrafos de uma cena (31 px; 30 nas cenas densas)."""
    out = "".join(f'<p data-r="" data-d="{min(d0 + i, 10)}" style="margin:0;font-size:{fs}px;line-height:1.42;color:{"#C9D4DA" if escuro_ else BODY}">'
                  f'{escuro(t) if escuro_ else rich(t)}</p>' for i, t in enumerate(itens))
    return f'<div style="display:flex;flex-direction:column;gap:14px">{out}</div>'


def ferramenta(t, rot="A ferramenta que ficou"):
    """Caixa ciano-clara com filete à esquerda: o que ficou de uma fase."""
    return (f'<div data-r="" data-d="3" style="display:flex;flex-direction:column;gap:8px;padding:18px 26px;background:{CL};border-left:4px solid {C}">'
            f'{label(rot, CD)}<span style="font-family:{TITLE};font-size:30px;font-weight:600;line-height:1.3;color:{INK}">{rich(t)}</span></div>')


def marcador(etapa, rot=None, escuro_=False):
    """Onde estamos na jornada: um ponto por capítulo; o de agora em ciano, maior, com anel. Sem jornada definida, não aparece."""
    if not JORNADA:
        return ""
    i = JORNADA.index(etapa)
    apagado, feito = ("#3A4A55", "#C9D4DA") if escuro_ else ("#C5D0D7", INK)
    pts = []
    for k in range(len(JORNADA)):
        agora = k == i
        cls = ' class="mv-ponto"' if agora else ""
        pos = "position:relative;" if agora else ""
        tam = 18 if agora else 11
        cor = C if agora else (feito if k < i else apagado)
        pts.append(f'<span{cls} style="{pos}width:{tam}px;height:{tam}px;border-radius:50%;flex:none;background:{cor}"></span>')
    fio = f'<span style="width:20px;height:2px;flex:none;background:{apagado}"></span>'
    return (f'<div data-r="" data-d="1" style="display:flex;align-items:center;gap:18px">'
            f'<div style="display:flex;align-items:center">{fio.join(pts)}</div>'
            f'<span style="font-size:19px;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:{C}">{rot or etapa}</span></div>')


def _rotulo_solto(rot, escuro_=True):
    """Sem jornada, a virada mostra só o rótulo (caixa alta, ciano)."""
    return f'<span data-r="" data-d="1" style="font-size:19px;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:{C}">{rot}</span>' if rot else ""


def _topo(etapa, rot, escuro_):
    return marcador(etapa, rot, escuro_) if (JORNADA and etapa in JORNADA) else _rotulo_solto(rot or etapa, escuro_)


# ---------------------------------------------------------------- slides da história
def _virada_texto(etapa, linha1, linha2, rot, apoio, size2=78):
    ap = (f'<p data-r="" data-d="3" style="margin:0;font-size:30px;line-height:1.4;color:#9FB0BA">{escuro(apoio)}</p>' if apoio else "")
    return (_topo(etapa, rot, True)
            + f'<p data-r="" data-d="2" style="margin:0;font-family:{TITLE};font-size:54px;font-weight:500;line-height:1.2;color:#C9D4DA">{escuro(linha1)}</p>'
            + f'<p class="mv-nitida" style="margin:0;font-family:{TITLE};font-size:{size2}px;font-weight:700;line-height:1.1;letter-spacing:-0.015em;color:#FFFFFF">{escuro(linha2)}</p>'
            + ap + f'<div class="mv-barra" style="width:140px;height:4px;background:{C}"></div>')


def virada(etapa, linha1, linha2, notas, rot=None, apoio=""):
    """A virada da história: fundo escuro, sem foto. Frase de abertura (54), frase forte (78) que sai do desfoque, apoio (30)."""
    def _v(n):
        inner = '<div style="display:flex;flex-direction:column;gap:34px;max-width:1500px">' + _virada_texto(etapa, linha1, linha2, rot, apoio) + '</div>'
        return section(n, rot or etapa, notas, inner, "", variant="escuro")
    return _v


def virada_foto(etapa, linha1, linha2, notas, nome, arq, foco, rot=None, apoio=""):
    """A foto do slide anterior (foto_viva com o mesmo nome e o mesmo foco) abre na tela inteira, escurecida, atrás da frase.
    Os dois slides entram com D.add_morph."""
    def _v(n):
        k = imagem(_arq(arq), larg=1920)
        sombra = ('<div style="position:absolute;inset:0;background:linear-gradient(to right, rgba(17,26,33,0.95) 0%, '
                  'rgba(17,26,33,0.86) 48%, rgba(17,26,33,0.5) 100%)"></div>')
        txt = (f'<div style="position:absolute;left:96px;top:0;bottom:0;width:1500px;display:flex;flex-direction:column;justify-content:center;gap:34px">'
               + _virada_texto(etapa, linha1, linha2, rot, apoio) + '</div>')
        num = f'<span style="position:absolute;right:56px;bottom:40px;font-size:20px;color:#7F919D">{n:02d}</span>'
        return (f'<section data-label="{attr(rot or etapa)}" data-speaker-notes="{attr(notas)}" style="background:{DARK};color:#FFFFFF;font-family:Inter,sans-serif">'
                + mf(nome, k, 0, 0, 1920, 1080, foco) + m(f"sobre-{n}", sombra + txt, "position:absolute;inset:0") + num + '</section>\n')
    return _v


def virada_quadro(etapa, linha1, linha2, notas, nome, arq, foco, legenda, rot=None, apoio="", QW=810):
    """A foto em pé do slide anterior abre num quadro da altura da tela, à direita; a frase (72) à esquerda.
    QW = 1080 x a proporção da foto mostra a foto inteira. Os dois slides entram com D.add_morph."""
    def _v(n):
        k = imagem(_arq(arq), larg=1920)
        txt = (f'<div style="position:absolute;left:96px;top:0;bottom:0;width:{1920 - QW - 96 - 90}px;display:flex;flex-direction:column;justify-content:center;gap:34px">'
               + _virada_texto(etapa, linha1, linha2, rot, apoio, 72) + '</div>')
        # o escurecimento começa 4 px antes da foto e usa a curva longa: com rampa curta, a borda da foto vira uma linha clara
        sobre = (f'<div style="position:absolute;left:{1920 - QW - 4}px;top:0;width:{QW + 4}px;height:1080px">'
                 f'<div style="position:absolute;inset:0;background:linear-gradient(to right, rgba(17,26,33,1) 0%, rgba(17,26,33,.94) 8%, '
                 f'rgba(17,26,33,.75) 16%, rgba(17,26,33,.4) 26%, rgba(17,26,33,0) 40%), '
                 f'linear-gradient(to top, rgba(17,26,33,0.8) 0%, rgba(17,26,33,0) 24%)"></div>'
                 f'<span style="position:absolute;left:40px;right:26px;bottom:34px;font-size:20px;line-height:1.3;color:#FFFFFF">{legenda}</span></div>')
        num = f'<span style="position:absolute;left:96px;bottom:40px;font-size:20px;color:#7F919D">{n:02d}</span>'
        return (f'<section data-label="{attr(rot or etapa)}" data-speaker-notes="{attr(notas)}" style="background:{DARK};color:#FFFFFF;font-family:Inter,sans-serif">'
                + mf(nome, k, 1920 - QW, 0, QW, 1080, foco) + m(f"sobre-{n}", txt + sobre, "position:absolute;inset:0") + num + '</section>\n')
    return _v


def cena(etapa, quando, titulo, corpo, direita, notas, fonte="", larg=860, escuro_=False, rot=None):
    """Uma cena: à esquerda, o marcador, o ano (78, ciano), o título (58) e o corpo (paras + ferramenta);
    à direita, a foto de ponta a ponta (larg px). Entre fotos, 6 px de divisão sempre escura."""
    def _c(n):
        bg, tc = (DARK, "#FFFFFF") if escuro_ else (BG, INK)
        tit = escuro(titulo) if escuro_ else rich(titulo)
        esq = (f'<div style="position:absolute;left:110px;top:0;bottom:0;width:{1920 - larg - 200}px;display:flex;flex-direction:column;'
               f'justify-content:center;gap:30px;padding-bottom:30px;box-sizing:border-box">'
               + _topo(etapa, rot, escuro_)
               + f'<div style="display:flex;flex-direction:column;gap:14px">'
               f'<span data-r="" data-d="1" style="font-family:{TITLE};font-size:78px;font-weight:600;line-height:1;letter-spacing:-0.02em;color:{C}">{quando}</span>'
               f'<h2 data-r="" data-d="2" style="margin:0;font-family:{TITLE};font-weight:700;font-size:58px;line-height:1.12;letter-spacing:-0.015em;color:{tc}">{tit}</h2></div>'
               + corpo + '</div>')
        rod = (f'<div style="position:absolute;left:110px;bottom:38px;display:flex;gap:26px;align-items:center;font-size:18px;color:{"#7F919D" if escuro_ else MUTED}">'
               f'<span>{n:02d}</span><span>{rich(fonte)}</span></div>')
        dir_ = f'<div style="position:absolute;right:0;top:0;width:{larg}px;height:1080px;display:flex;gap:6px;background:{DARK}">{direita}</div>'
        return (f'<section data-label="{attr(rot or (etapa + " · " + quando))}" data-speaker-notes="{attr(notas)}" '
                f'style="background:{bg};color:{tc};font-family:Inter,sans-serif">{esq}{rod}{dir_}</section>\n')
    return _c


MASCARA_ATO = ("-webkit-mask-image:linear-gradient(to right, rgba(17,26,33,0) 0%, rgba(17,26,33,.06) 8%, rgba(17,26,33,.25) 16%, rgba(17,26,33,.6) 26%, rgba(17,26,33,1) 40%);"
               "mask-image:linear-gradient(to right, rgba(17,26,33,0) 0%, rgba(17,26,33,.06) 8%, rgba(17,26,33,.25) 16%, rgba(17,26,33,.6) 26%, rgba(17,26,33,1) 40%)")


def ato(n, num, title, apoio, notes, foto_, foco=(0.5, 0.5), zoom=None, remendo=(), rot="Parte", total=None):
    """Abertura de parte (ou ato): rótulo "Parte 1 de 4", título 96 que sai do desfoque, barra 120x5, apoio 34;
    à direita, a foto da fase em tom marinho, que entra pela direita. A borda some numa máscara da própria foto (sem fio claro).
    Use: D.add(ato, "1", "Quem sou eu", "apoio", "notas", "foto.jpg", (0.5, 0.4), total=4)."""
    FW = 720
    rotulo = f"{rot} {num} de {total}" if total else f"{rot} {num}"
    inner = (f'<div style="position:absolute;left:0;top:0;width:{1920 - FW}px;height:1080px;display:flex;flex-direction:column;justify-content:center;padding:0 120px;box-sizing:border-box;gap:30px">'
             f'<span data-r="" data-d="1" style="font-size:22px;font-weight:700;letter-spacing:0.18em;text-transform:uppercase;color:{C}">{rotulo}</span>'
             f'<h2 class="mv-nitida" style="margin:0;font-family:{TITLE};font-weight:700;font-size:96px;line-height:1.02;letter-spacing:-0.02em;color:#FFFFFF">{rich(title)}</h2>'
             f'<div class="mv-barra" style="width:120px;height:5px;background:{C}"></div>'
             f'<p data-r="" data-d="3" style="margin:0;font-size:34px;line-height:1.35;color:#9FB0BA">{rich(apoio)}</p></div>'
             f'<div class="mv-entra-dir" style="position:absolute;right:0;top:0;width:{FW}px;height:1080px;overflow:hidden;{MASCARA_ATO}">'
             f'<img class="mv-respira" src="{_b64(foto_, FW, 1080, foco, (), tom=True, zoom=zoom, remendo=remendo)}" alt="" style="display:block;width:{FW}px;height:1080px;object-fit:cover"/></div>'
             f'<span style="position:absolute;right:56px;bottom:40px;font-size:20px;color:#7F919D">{n:02d}</span>')
    return (f'<section data-label="{attr(rotulo + " · " + title)}" data-speaker-notes="{attr(notes)}" '
            f'style="background:{DARK};color:#FFFFFF;font-family:Inter,sans-serif">{inner}</section>\n')


# ---------------------------------------------------------------- capa, epígrafe e fecho
CAPA_X0, CAPA_G = 880, 6
CAPA_TW = (1920 - CAPA_X0 - CAPA_G * 2) // 3


def capa(eyebrow, titulo, sub, assinatura, faixas, notas):
    """Capa sem os círculos padrão: à esquerda, logo, rótulo, título 96, barra, subtítulo 36 e assinatura;
    à direita, três faixas de foto. faixas = [(arquivo, foco, rótulo, zoom, tom)]: as do passado em tom marinho,
    a de hoje em cor, com faixa ciano de 6 px no topo. Os nomes "faixa-1..3" viajam para a epígrafe (Morph): use D.add_morph."""
    def _c(n):
        cols = []
        for i, (f, fc, nome, zm, tm) in enumerate(faixas):
            ult = i == len(faixas) - 1
            k = imagem(_arq(f), larg=1920, zoom=zm, tom=TOM if tm else None)
            cols.append(f'<div style="position:absolute;left:{CAPA_X0 + i * (CAPA_TW + CAPA_G)}px;top:0;width:{CAPA_TW}px;height:1080px">'
                        + mf(f"faixa-{i + 1}", k, 0, 0, CAPA_TW, 1080, fc)
                        + f'<div data-r="" data-d="{i + 2}" style="position:absolute;inset:0;pointer-events:none">'
                        f'<div style="position:absolute;inset:0;background:linear-gradient(to top, rgba(17,26,33,0.96) 0%, rgba(17,26,33,0.5) 24%, rgba(17,26,33,0) 46%)"></div>'
                        + (f'<div style="position:absolute;left:0;right:0;top:0;height:6px;background:{C}"></div>' if ult else "")
                        + f'<span style="position:absolute;left:26px;right:20px;bottom:60px;font-family:{TITLE};font-size:28px;font-weight:600;line-height:1;white-space:nowrap;'
                        f'color:{C if ult else "#FFFFFF"}">{nome}</span></div></div>')
        esq = (f'<img src="{LOGO_BRANCA}" alt="VMB Invest" data-r="" data-d="1" style="position:absolute;left:120px;top:110px;height:58px;width:auto"/>'
               '<div style="position:absolute;left:120px;top:320px;width:690px;display:flex;flex-direction:column">'
               f'<span data-r="" data-d="1" style="font-size:20px;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:{C}">{eyebrow}</span>'
               f'<h1 class="mv-nitida" style="margin:26px 0 0;font-family:{TITLE};font-weight:700;font-size:96px;line-height:1.02;letter-spacing:-0.02em;color:#FFFFFF">{titulo}</h1>'
               f'<div class="mv-barra" style="width:120px;height:5px;background:{C};margin-top:42px"></div>'
               f'<p data-r="" data-d="3" style="margin:30px 0 0;font-family:{TITLE};font-weight:500;font-size:36px;line-height:1.3;color:#C9D4DA">{sub}</p></div>'
               f'<span data-r="" data-d="4" style="position:absolute;left:120px;bottom:90px;font-size:19px;letter-spacing:0.1em;text-transform:uppercase;color:#7F919D">{assinatura}</span>')
        return (f'<section data-label="Capa" data-speaker-notes="{attr(notas)}" style="background:{DARK};color:#FFFFFF;font-family:Inter,sans-serif">'
                f'{esq}{"".join(cols)}</section>\n')
    return _c


def epigrafe(frase, autor, abertura, faixas, notas, rotulos=None):
    """Frase-símbolo (128) que sai do desfoque, autor (26), barra 140x4 e frase de abertura (54).
    As três faixas da capa encolhem e viram três quadros à direita (Morph): use D.add_morph logo depois da capa."""
    def _e(n):
        QW = 136; QH = round(QW * 1080 / CAPA_TW); X, Y = 1380, 290
        out = ""
        for i, (f, fc, nome, zm, tm) in enumerate(faixas):
            ult = i == len(faixas) - 1
            k = imagem(_arq(f), larg=1920, zoom=zm, tom=TOM if tm else None)
            x = X + i * (QW + 18)
            out += mf(f"faixa-{i + 1}", k, x, Y, QW, QH, fc)
            r = (rotulos or [])[i] if rotulos else nome
            out += (f'<span data-r="" data-d="{i + 4}" style="position:absolute;left:{x}px;top:{Y + QH + 16}px;width:{QW}px;font-size:18px;font-weight:700;'
                    f'letter-spacing:0.12em;text-transform:uppercase;color:{C if ult else "#C9D4DA"}">{r}</span>')
        inner = ('<div style="display:flex;flex-direction:column;gap:34px;max-width:1180px">'
                 f'<p class="mv-nitida" style="margin:0;font-family:{TITLE};font-size:128px;font-weight:700;line-height:1;letter-spacing:-0.025em;color:#FFFFFF">{frase}</p>'
                 f'<span data-r="" data-d="3" style="font-size:26px;color:#9FB0BA">{autor}</span>'
                 f'<div class="mv-barra" style="width:140px;height:4px;background:{C}"></div>'
                 f'<p data-r="" data-d="3" style="margin:0;font-family:{TITLE};font-size:54px;font-weight:500;line-height:1.25;color:#C9D4DA">{abertura}</p></div>' + out)
        return section(n, "Epígrafe", notas, inner, "", variant="escuro")
    return _e


def fecho(linha1, forte, linha3, linha4, notas):
    """O fecho responde à capa: linha 1 (64/500, apagada), frase forte (120/700, lenta), barra, linha 3 (48/600), "Obrigado. Perguntas?" (36).
    forte aceita HTML: 'Mas a vida <span style="color:#12B6D3">tinha outros.</span>'."""
    def _f(n):
        inner = ('<div style="display:flex;flex-direction:column;gap:22px;max-width:1500px">'
                 f'<p data-r="" data-d="1" style="margin:0;font-family:{TITLE};font-size:64px;font-weight:500;line-height:1.15;color:#9FB0BA">{linha1}</p>'
                 f'<p class="mv-nitida mv-lenta" style="margin:0;font-family:{TITLE};font-size:120px;font-weight:700;line-height:1.05;letter-spacing:-0.02em;color:#FFFFFF">{forte}</p>'
                 f'<div class="mv-barra" style="width:140px;height:4px;background:{C};margin-top:22px"></div>'
                 f'<p data-r="" data-d="3" style="margin:12px 0 0;font-family:{TITLE};font-size:48px;font-weight:600;color:#FFFFFF">{linha3}</p>'
                 f'<p data-r="" data-d="3" style="margin:0;font-family:{TITLE};font-size:36px;font-weight:500;color:#7F919D">{linha4}</p></div>')
        return section(n, "Fecho", notas, inner, "", variant="escuro")
    return _f


# ---------------------------------------------------------------- dados que se mexem (gráfico concreto, nunca porcentagem solta)
def quadrados(total, destaque, por_linha=20, tam=30, gap=8, legenda=""):
    """"Cada quadrado é um cliente": total quadrados, os primeiros `destaque` em ciano. Varre da esquerda (data-varre)."""
    qs = "".join(f'<span style="width:{tam}px;height:{tam}px;background:{C if k < destaque else "#9FB3BF"}"></span>' for k in range(total))
    leg = f'<span style="font-size:20px;color:{MUTED}">{rich(legenda)}</span>' if legenda else ""
    return (f'<div style="display:flex;flex-direction:column;gap:14px">'
            f'<div data-varre="0" style="display:grid;grid-template-columns:repeat({por_linha},{tam}px);gap:{gap}px">{qs}</div>{leg}</div>')


def numero_grande(valor, legenda, destaque=False, size=96):
    """Número que conta do zero até o valor (data-conta). Montserrat 700, espaço -0,02em."""
    cor = C if destaque else INK
    return (f'<div data-r="" data-d="2" style="display:flex;flex-direction:column;gap:8px">'
            f'<span data-conta="0" style="font-family:{TITLE};font-size:{size}px;font-weight:700;line-height:1;letter-spacing:-0.02em;color:{cor}">{valor}</span>'
            f'<span style="font-size:24px;line-height:1.35;color:{BODY}">{rich(legenda)}</span></div>')


def barras_em_pe(itens, alto=420, larg=120, gap=48):
    """Barras que sobem juntas (data-anima="cresce", do closerbase). itens = [(rótulo, valor 0..1, texto do valor, destaque)]."""
    cols = "".join(
        f'<div style="display:flex;flex-direction:column;align-items:center;gap:12px;width:{larg}px">'
        f'<span style="font-family:{TITLE};font-size:28px;font-weight:700;color:{CD if d else INK}">{t}</span>'
        f'<div style="width:{larg}px;height:{int(alto * v)}px;background:{C if d else "#9FB3BF"}"></div>'
        f'<span style="font-size:22px;color:{MUTED}">{r}</span></div>' for r, v, t, d in itens)
    return f'<div data-anima="cresce" style="display:flex;align-items:flex-end;gap:{gap}px;height:{alto + 110}px">{cols}</div>'
