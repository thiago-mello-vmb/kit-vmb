#!/usr/bin/env python3
"""Camada gráfica dos vídeos: legendas, textos e efeitos animados, desenhados no próprio Mac (sem IA,
então não precisam do rótulo de IA do Instagram). Usado pelo video_editar.py.

Marca: ciano #12B6D3 como único destaque, cartões no marinho, cantos retos, ícones de traço (nunca cheios
nem em bola colorida). Letra: Montserrat, se estiver instalada no Mac (Google Fonts); se não, Avenir Next.

Cada item tem "de" e "ate" no tempo do vídeo FINAL e um "tipo":
  legenda  bloco de legenda (vem do SRT)          {texto, y, tam, destaques}
  texto    título ou frase na tela                {texto, y, tam, caixa, anim, destaques}
  numero   número que conta até o valor           {valor, de_valor, prefixo, sufixo, rotulo, y, conta, casas}
  icone    ícone de traço num cartão, com rótulo  {nome, rotulo, x, y, tam}
  lista    itens que entram um a um, com marcador {itens, tempos | intervalo, y, marcador, tam}
  imagem   foto em cartão ou em tela cheia        {arquivo, modo: cartao|cheia, x, y, largura, giro, proporcao, foco}
  atras    texto grande ATRÁS da pessoa           {texto, y, tam, cor}  (precisa das máscaras do Vision)
Animações ("anim"): pop | subir | deslizar | fade | nenhuma.
Folha com todos os ícones: PY video_graficos.py icones.jpg
"""
import bisect
import math
import os
import re
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

ACENTO = (18, 182, 211)      # ciano da marca, o único destaque
TINTA = (17, 26, 33)         # marinho escuro dos cartões
BRANCO = (255, 255, 255)
CLARO = (201, 212, 218)
ENTRA, SAI = 0.35, 0.18
ICONES = ["escudo", "coracao", "casa", "familia", "pessoa", "check", "x", "alerta", "relogio",
          "dinheiro", "saude", "calendario", "guarda_chuva", "crescimento"]
ORDEM = {"imagem": 0, "atras": 1, "icone": 2, "numero": 2, "linha": 2, "texto": 3, "legenda": 4}


def cor(c, padrao=BRANCO):
    if c is None:
        return padrao
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c)


MONTSERRAT = {"Bold": "Montserrat-Bold.ttf", "Heavy": "Montserrat-Bold.ttf", "Demi Bold": "Montserrat-SemiBold.ttf"}
PASTAS_FONTE = [os.path.expanduser("~/Library/Fonts"), "/Library/Fonts"]


@lru_cache(maxsize=64)
def fonte(tam, peso="Bold"):
    for pasta in PASTAS_FONTE:  # Montserrat instalada pela pessoa (arquivos estáticos do Google Fonts)
        p = os.path.join(pasta, MONTSERRAT.get(peso, "Montserrat-Bold.ttf"))
        if os.path.exists(p):
            return ImageFont.truetype(p, tam)
    caminho = "/System/Library/Fonts/Avenir Next.ttc"
    for i in range(12):
        try:
            f = ImageFont.truetype(caminho, tam, index=i)
        except Exception:
            break
        if f.getname()[1] == peso:
            return f
    return ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", tam)


_D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))


def medir(txt, f):
    return _D.textlength(txt, font=f)


def quebrar(texto, f, largura_max):
    """Quebra em linhas equilibradas (nada de uma palavra sozinha na última linha)."""
    linhas = []
    for par in texto.split("\n"):
        palavras = par.split()
        if not palavras:
            continue
        n, atual = 1, ""
        for p in palavras:
            teste = (atual + " " + p).strip()
            if medir(teste, f) <= largura_max or not atual:
                atual = teste
            else:
                n, atual = n + 1, p
        if n == 1:
            linhas.append(par.strip())
            continue
        melhor, melhor_w = None, 1e9

        def tenta(resto, k, acc):
            nonlocal melhor, melhor_w
            if k == 1:
                cand = acc + [" ".join(resto)]
                w = max(medir(c, f) for c in cand)
                if w < melhor_w:
                    melhor, melhor_w = cand, w
                return
            for i in range(1, len(resto) - k + 2):
                tenta(resto[i:], k - 1, acc + [" ".join(resto[:i])])

        if len(palavras) <= 14:
            tenta(palavras, n, [])
        linhas += melhor or [par]
    return linhas


def _norm(p):
    return re.sub(r"[^\wÀ-ÿ%$]", "", p.lower())


def marcar(palavras, destaques):
    """Índices das palavras que entram em algum destaque (palavra ou expressão)."""
    alvo = [[_norm(x) for x in d.split()] for d in destaques or []]
    n = [_norm(p) for p in palavras]
    out = set()
    for a in alvo:
        for i in range(len(n) - len(a) + 1):
            if n[i:i + len(a)] == a:
                out.update(range(i, i + len(a)))
    return out


# ---------- easing ----------
def ease_back(x):
    c1 = 1.70158
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def ease_cubic(x):
    return 1 - (1 - x) ** 3


# ---------- ícones de traço (nunca cheios nem em bola colorida), desenhados em 4x e reduzidos ----------
def _bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


def icone_img(nome, tam, traco=ACENTO):
    """Ícone de traço sobre fundo transparente."""
    N = tam * 4
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = cor(traco)
    m, a = 0.1, 0.8

    def P(x, y):
        return (N * (m + a * x), N * (m + a * y))

    def L(v):
        return max(1, int(N * a * v))

    def R(x0, y0, x1, y1):
        return [P(x0, y0), P(x1, y1)]

    w = L(0.07)

    def linha(pts, fechar=False):
        pts = list(pts)
        if fechar:
            pts = pts + pts[:2]
        d.line(pts, fill=c, width=w, joint="curve")
        if not fechar:  # pontas redondas
            for p in (pts[0], pts[-1]):
                d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=c)

    def circulo(x0, y0, x1, y1):
        d.ellipse(R(x0, y0, x1, y1), outline=c, width=w)

    def ombros(x0, y0, x1, y1):
        d.arc(R(x0, y0, x1, y0 + 2 * (y1 - y0)), 180, 360, fill=c, width=w)

    if nome == "escudo":
        pts = [P(0.08, 0.16), P(0.5, 0.0), P(0.92, 0.16)]
        pts += [P(*q) for q in _bez((0.92, 0.16), (0.95, 0.75), (0.5, 1.0))][1:]
        pts += [P(*q) for q in _bez((0.5, 1.0), (0.05, 0.75), (0.08, 0.16))][1:-1]
        linha(pts, fechar=True)
        linha([P(0.3, 0.5), P(0.45, 0.65), P(0.72, 0.36)])
    elif nome == "coracao":
        pts = []
        for i in range(120):
            t = 2 * math.pi * i / 120
            x = 16 * math.sin(t) ** 3
            y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append(P(0.5 + x / 34, 0.5 + (y - 2.5) / 31))
        linha(pts, fechar=True)
    elif nome == "casa":
        linha([P(0.0, 0.48), P(0.5, 0.06), P(1.0, 0.48)])
        linha([P(0.17, 0.42), P(0.17, 1.0), P(0.83, 1.0), P(0.83, 0.42)])
        linha([P(0.4, 1.0), P(0.4, 0.68), P(0.6, 0.68), P(0.6, 1.0)])
    elif nome == "pessoa":
        circulo(0.3, 0.02, 0.7, 0.42)
        ombros(0.08, 0.58, 0.92, 1.0)
    elif nome == "familia":
        circulo(0.06, 0.06, 0.34, 0.34)
        circulo(0.66, 0.06, 0.94, 0.34)
        ombros(0.0, 0.46, 0.4, 0.76)
        ombros(0.6, 0.46, 1.0, 0.76)
        circulo(0.39, 0.4, 0.61, 0.62)
        ombros(0.33, 0.74, 0.67, 1.0)
    elif nome == "check":
        linha([P(0.05, 0.55), P(0.37, 0.86), P(0.97, 0.18)])
    elif nome == "x":
        linha([P(0.12, 0.12), P(0.88, 0.88)])
        linha([P(0.88, 0.12), P(0.12, 0.88)])
    elif nome == "alerta":
        linha([P(0.5, 0.04), P(0.98, 0.94), P(0.02, 0.94)], fechar=True)
        linha([P(0.5, 0.38), P(0.5, 0.64)])
        d.ellipse(R(0.45, 0.74, 0.55, 0.84), fill=c)
    elif nome == "relogio":
        circulo(0, 0, 1, 1)
        linha([P(0.5, 0.22), P(0.5, 0.5), P(0.72, 0.62)])
    elif nome == "dinheiro":
        circulo(0, 0, 1, 1)
        f = fonte(L(0.4), "Bold")
        cx, cy = P(0.5, 0.5)
        d.text((cx, cy), "R$", font=f, fill=c, anchor="mm")
    elif nome == "saude":
        e0, e1 = 0.34, 0.66
        linha([P(e0, 0.04), P(e1, 0.04), P(e1, e0), P(0.96, e0), P(0.96, e1), P(e1, e1), P(e1, 0.96),
               P(e0, 0.96), P(e0, e1), P(0.04, e1), P(0.04, e0), P(e0, e0)], fechar=True)
    elif nome == "calendario":
        linha([P(0.02, 0.14), P(0.98, 0.14), P(0.98, 0.98), P(0.02, 0.98)], fechar=True)
        linha([P(0.02, 0.38), P(0.98, 0.38)])
        linha([P(0.28, 0.02), P(0.28, 0.24)])
        linha([P(0.72, 0.02), P(0.72, 0.24)])
        for yy in (0.58, 0.8):
            for xx in (0.26, 0.5, 0.74):
                d.ellipse(R(xx - 0.045, yy - 0.045, xx + 0.045, yy + 0.045), fill=c)
    elif nome == "guarda_chuva":
        d.arc(R(0.0, 0.08, 1.0, 0.92), 180, 360, fill=c, width=w)
        linha([P(0.0, 0.5), P(1.0, 0.5)])
        linha([P(0.5, 0.5), P(0.5, 0.86)])
        d.arc(R(0.3, 0.74, 0.5, 0.98), 0, 180, fill=c, width=w)
    elif nome == "crescimento":
        for x0, h in ((0.04, 0.32), (0.38, 0.56), (0.72, 0.84)):
            linha([P(x0, 1.0), P(x0, 1.0 - h), P(x0 + 0.24, 1.0 - h), P(x0 + 0.24, 1.0)], fechar=True)
    else:
        raise SystemExit("ícone desconhecido: %s (tem: %s)" % (nome, ", ".join(ICONES)))
    return im.resize((tam, tam), Image.LANCZOS)


# ---------- peças (tiles) ----------
def colar(base, tile, x, y):
    """alpha_composite que aceita tile saindo da tela."""
    sx, sy = max(0, -x), max(0, -y)
    x, y = max(0, x), max(0, y)
    w = min(tile.width - sx, base.width - x)
    h = min(tile.height - sy, base.height - y)
    if w > 0 and h > 0:
        base.alpha_composite(tile, (x, y), (sx, sy, sx + w, sy + h))


def tile_texto(it, W, H):
    s = W / 1080
    tam = int(it.get("tam", 66) * s)
    peso = it.get("peso", "Heavy" if it["tipo"] == "atras" else "Bold")
    f = fonte(tam, peso)
    linhas = quebrar(it["texto"], f, int(W * it.get("largura", 0.84)))
    while tam > 20 and max(medir(l, f) for l in linhas) > W * 0.94:  # palavra maior que a tela: diminui a letra
        tam = int(tam * 0.94)
        f = fonte(tam, peso)
        linhas = quebrar(it["texto"], f, int(W * it.get("largura", 0.84)))
    alt = int(tam * (1.0 if it["tipo"] == "atras" else 1.22))
    stroke = 0 if it["tipo"] == "atras" or it.get("caixa") else max(3, tam // 11)
    pad = int(tam * 0.4) + stroke
    larg = max(medir(l, f) for l in linhas)
    tw, th = int(larg + 2 * pad), int(alt * len(linhas) + 2 * pad)
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cor_txt = cor(it.get("cor"))
    cor_dest = cor(it.get("cor_destaque"), ACENTO)
    todas = [p for l in linhas for p in l.split()]
    dest = marcar(todas, it.get("destaques"))
    k = 0
    for i, linha in enumerate(linhas):
        lw = medir(linha, f)
        x = (tw - lw) / 2
        y = pad + i * alt
        if it.get("caixa"):
            bp = int(tam * 0.28)
            d.rectangle([x - bp, y - bp * 0.6, x + lw + bp, y + alt - bp * 0.2],
                        fill=cor(it.get("cor_caixa"), TINTA) + (int(it.get("opacidade_caixa", 0.75) * 255),))
        for p in linha.split():
            c = cor_dest if k in dest else cor_txt
            d.text((x, y), p, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
            x += medir(p + " ", f)
            k += 1
    cx, cy = W * it.get("x", 0.5), H * it.get("y", 0.7)
    it["_caixa"] = ((cx - larg / 2) / W, (cy - alt * len(linhas) / 2) / H, (cx + larg / 2) / W, (cy + alt * len(linhas) / 2) / H)
    return img


def fmt_num(v, it):
    casas = it.get("casas", 0)
    s = ("{:,.%df}" % casas).format(v).replace(",", "X").replace(".", ",").replace("X", ".")
    return s


def valor_em(it, a):
    conta = it.get("conta", 1.4)
    x = min(max((a - 0.12) / conta, 0.0), 1.0)
    v0, v1 = it.get("de_valor", 0), it["valor"]
    v = v0 + (v1 - v0) * ease_cubic(x)
    passo = it.get("passo") or (10 ** max(0, len(str(int(abs(v1)))) - 3) if not it.get("casas") else 0)
    if passo:
        v = round(v / passo) * passo
    if x >= 1:
        v = v1
    return fmt_num(v, it)


def tile_numero(it, txt, W, H):
    s = W / 1080
    fv = fonte(int(it.get("tam", 140) * s), "Heavy")
    fp = fonte(int(it.get("tam", 140) * s * 0.5), "Heavy")
    fr = fonte(int(44 * s), "Demi Bold")
    pre, suf = it.get("prefixo", ""), it.get("sufixo", "")
    final = fmt_num(it["valor"], it)
    rot = it.get("rotulo", "")
    pad = int(50 * s)
    gap = int(12 * s)
    w_pre = medir(pre, fp) + (gap if pre else 0)
    w_suf = medir(suf, fp) + (gap if suf else 0)
    w_val = w_pre + medir(final, fv) + w_suf
    rot_l = quebrar(rot, fr, int(W * 0.7)) if rot else []
    w_rot = max([medir(l, fr) for l in rot_l] or [0])
    tw = int(max(w_val, w_rot) + 2 * pad)
    hv = int(fv.size * 1.12)
    hr = int(fr.size * 1.3) * len(rot_l)
    th = int(pad * 0.8 + hv + hr + pad * 0.9)
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, tw - 1, th - 1], fill=TINTA + (232,))
    d.rectangle([0, 0, tw - 1, max(4, int(6 * s))], fill=ACENTO + (255,))
    w_now = w_pre + medir(txt, fv) + w_suf
    x = (tw - w_now) / 2
    base_y = pad * 0.8 + hv * 0.82
    if pre:
        d.text((x, base_y), pre, font=fp, fill=ACENTO, anchor="ls")
        x += w_pre
    d.text((x, base_y), txt, font=fv, fill=BRANCO, anchor="ls")
    x += medir(txt, fv) + gap
    if suf:
        d.text((x, base_y), suf, font=fp, fill=ACENTO, anchor="ls")
    y = pad * 0.8 + hv
    for l in rot_l:
        d.text(((tw - medir(l, fr)) / 2, y), l, font=fr, fill=CLARO)
        y += int(fr.size * 1.3)
    cx, cy = W * it.get("x", 0.5), H * it.get("y", 0.22)
    it["_caixa"] = ((cx - tw / 2) / W, (cy - th / 2) / H, (cx + tw / 2) / W, (cy + th / 2) / H)
    return img


def tile_icone(it, W, H):
    s = W / 1080
    D = int(it.get("tam", 200) * s)
    rot = it.get("rotulo", "")
    f = fonte(int(it.get("tam_rotulo", 50) * s), "Bold")
    st = max(3, f.size // 11)
    wr = medir(rot, f) if rot else 0
    tw = int(max(D, wr + 2 * st) + 20 * s)
    th = D + (int(f.size * 1.5) if rot else 0) + int(10 * s)
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    # cartão quadrado no marinho, com o ícone de traço em ciano
    card = Image.new("RGBA", (D, D), TINTA + (232,))
    ImageDraw.Draw(card).rectangle([0, 0, D - 1, max(4, int(6 * s))], fill=ACENTO + (255,))
    ic = icone_img(it["nome"], int(D * 0.62), it.get("traco", ACENTO))
    card.alpha_composite(ic, ((D - ic.width) // 2, (D - ic.height) // 2 + int(D * 0.02)))
    img.alpha_composite(card, (int((tw - D) / 2), 0))
    if rot:
        ImageDraw.Draw(img).text(((tw - wr) / 2, D + int(14 * s)), rot, font=f, fill=BRANCO,
                                 stroke_width=st, stroke_fill=(0, 0, 0, 255))
    cx, cy = W * it.get("x", 0.5), H * it.get("y", 0.2)
    it["_caixa"] = ((cx - tw / 2) / W, (cy - th / 2) / H, (cx + tw / 2) / W, (cy + th / 2) / H)
    return img


def tile_linha(it, W, H):
    s = W / 1080
    f = fonte(int(it.get("tam", 52) * s), "Bold")
    h = int(f.size * 1.95)
    D = int(h * 0.62)
    pad = int(h * 0.22)
    tw = int(it["_larg"] + D + 3 * pad + pad)
    img = Image.new("RGBA", (tw, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, tw - 1, h - 1], fill=TINTA + (228,))
    d.rectangle([0, 0, max(4, int(6 * s)), h - 1], fill=ACENTO + (255,))
    mk = it.get("marcador", "check")
    traco = CLARO if mk in ("x", "alerta") else ACENTO
    img.alpha_composite(icone_img(mk, D, traco), (pad, (h - D) // 2))
    d.text((pad * 2 + D, h / 2), it["texto"], font=f, fill=BRANCO, anchor="lm")
    cx, cy = W * it.get("x", 0.5), H * it["y"]
    it["_caixa"] = ((cx - tw / 2) / W, (cy - h / 2) / H, (cx + tw / 2) / W, (cy + h / 2) / H)
    return img


def _abrir(arquivo):
    im = Image.open(arquivo)
    im = ImageOps.exif_transpose(im).convert("RGB")
    return im


def _recortar(im, prop, fx=0.5, fy=0.4, zoom=1.0):
    w, h = im.size
    if w / h > prop:
        cw, ch = h * prop, h
    else:
        cw, ch = w, w / prop
    cw, ch = cw / zoom, ch / zoom
    x = min(max(fx * w - cw / 2, 0), w - cw)
    y = min(max(fy * h - ch / 2, 0), h - ch)
    return im.crop((int(x), int(y), int(x + cw), int(y + ch)))


def tile_imagem(it, W, H, quadro=0, fps=30):
    s = W / 1080
    foco = it.get("foco", [0.5, 0.4])
    if it.get("modo") == "cheia":
        dur = max(it["ate"] - it["de"], 0.1)
        z = 1.0 + it.get("zoom_lento", 0.06) * min(quadro / fps / dur, 1.0)
        src = it.setdefault("_src", _abrir(it["arquivo"]))
        im = _recortar(src, W / H, foco[0], foco[1], z).resize((W, H), Image.BICUBIC).convert("RGBA")
        it["_caixa"] = (0, 0, 1, 1)
        return im
    prop = it.get("proporcao", 0.8)
    larg = int(W * it.get("largura", 0.62))
    im = _recortar(_abrir(it["arquivo"]), prop, foco[0], foco[1]).resize((larg, int(larg / prop)), Image.LANCZOS)
    b = int(12 * s)
    w2, h2 = im.width + 2 * b, im.height + 2 * b
    sombra = int(30 * s)
    tile = Image.new("RGBA", (w2 + 2 * sombra, h2 + 2 * sombra), (0, 0, 0, 0))
    sh = Image.new("RGBA", tile.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([sombra, sombra + 14 * s, sombra + w2, sombra + h2 + 14 * s], fill=(0, 0, 0, 120))
    tile.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * s)))
    ImageDraw.Draw(tile).rectangle([sombra, sombra, sombra + w2, sombra + h2], fill=BRANCO + (255,))
    tile.paste(im, (sombra + b, sombra + b))
    giro = it.get("giro", 0)
    if giro:
        tile = tile.rotate(giro, resample=Image.BICUBIC, expand=True)
    cx, cy = W * it.get("x", 0.5), H * it.get("y", 0.3)
    it["_caixa"] = ((cx - w2 / 2) / W, (cy - h2 / 2) / H, (cx + w2 / 2) / W, (cy + h2 / 2) / H)
    return tile


# ---------- linha do tempo ----------
def expandir(graficos, W, H):
    """A lista vira uma linha por item, cada uma com sua entrada."""
    out = []
    for g in graficos:
        g = dict(g)
        if g["tipo"] != "lista":
            out.append(g)
            continue
        itens = g["itens"]
        n = len(itens)
        tempos = g.get("tempos") or [g["de"] + k * g.get("intervalo", 0.6) for k in range(n)]
        tam = g.get("tam", 52)
        f = fonte(int(tam * W / 1080), "Bold")
        larg = max(medir(t, f) for t in itens)
        passo = tam * 2.35 * (W / 1080) / H
        for k, txt in enumerate(itens):
            out.append({"tipo": "linha", "texto": txt, "de": tempos[k], "ate": g["ate"], "tam": tam, "_larg": larg,
                        "y": g.get("y", 0.25) + (k - (n - 1) / 2) * passo, "x": g.get("x", 0.5),
                        "marcador": g.get("marcador", "check"), "anim": g.get("anim", "deslizar"),
                        "som": g.get("som", True)})
    return out


def anim_padrao(it):
    return {"legenda": "nenhuma", "imagem": "pop", "atras": "subir", "linha": "deslizar"}.get(it["tipo"], "pop") \
        if it.get("modo") != "cheia" else "fade"


def estado(it, t, fps):
    if t < it["de"] or t >= it["ate"]:
        return None
    if it["tipo"] == "legenda" and not it.get("anim"):
        return (1.0, 1.0, 0)
    anim = it.get("anim") or anim_padrao(it)
    a, b = t - it["de"], it["ate"] - t
    pin = 1.0 if anim == "nenhuma" else min(a / ENTRA, 1.0)
    pout = 1.0 if anim == "nenhuma" else min(b / SAI, 1.0)
    extra = 0
    if it["tipo"] == "numero":
        extra = valor_em(it, a)
    elif it["tipo"] == "atras" and it.get("_mascaras"):
        extra = max(0, bisect.bisect_right(it["_tempos_m"], t) - 1)
    elif it["tipo"] == "imagem" and it.get("modo") == "cheia":
        extra = int(a * fps)
    return (round(pin, 3), round(pout, 3), extra)


def _tile(it, extra, W, H, fps):
    cache = it.setdefault("_tiles", {})
    chave = extra if it["tipo"] in ("numero", "imagem") else 0
    if chave not in cache:
        tp = it["tipo"]
        if tp in ("legenda", "texto", "atras"):
            cache[chave] = tile_texto(it, W, H)
        elif tp == "numero":
            cache[chave] = tile_numero(it, extra, W, H)
        elif tp == "icone":
            cache[chave] = tile_icone(it, W, H)
        elif tp == "linha":
            cache[chave] = tile_linha(it, W, H)
        elif tp == "imagem":
            if it.get("modo") == "cheia":
                cache.clear()
            cache[chave] = tile_imagem(it, W, H, extra, fps)
        else:
            raise SystemExit("tipo desconhecido: %s" % tp)
    return cache[chave]


def _mascara(it, idx, W, H):
    mc = it.setdefault("_mc", {})
    if idx not in mc:
        if len(mc) > 8:
            mc.clear()
        m = Image.open(it["_mascaras"][idx]).convert("L").resize((W, H), Image.BILINEAR)
        mc[idx] = ImageOps.invert(m.filter(ImageFilter.GaussianBlur(1.5)))
    return mc[idx]


def desenhar_item(img, it, st, W, H, fps):
    pin, pout, extra = st
    tile = _tile(it, extra, W, H, fps)
    anim = it.get("anim") or anim_padrao(it)
    sc, al, dx, dy = 1.0, 1.0, 0.0, 0.0
    if anim == "pop":
        sc, al = 0.55 + 0.45 * ease_back(pin), min(1.0, pin * 3)
    elif anim == "subir":
        dy, al = (1 - ease_cubic(pin)) * 60 * W / 1080, min(1.0, pin * 2)
    elif anim == "deslizar":
        dx, al = -(1 - ease_cubic(pin)) * 90 * W / 1080, min(1.0, pin * 2)
    elif anim == "fade":
        al = pin
    al *= pout
    if pout < 1:
        sc *= 0.96 + 0.04 * pout
    t2 = tile
    if abs(sc - 1) > 1e-3:
        t2 = tile.resize((max(1, int(tile.width * sc)), max(1, int(tile.height * sc))), Image.BICUBIC)
    if al < 0.999:
        t2 = t2.copy()
        t2.putalpha(t2.getchannel("A").point(lambda v: int(v * al)))
    if it.get("modo") == "cheia":
        cx, cy = W / 2, H / 2
    else:
        cx, cy = W * it.get("x", 0.5), H * it.get("y", 0.5)
    x, y = int(cx - t2.width / 2 + dx), int(cy - t2.height / 2 + dy)
    if it["tipo"] == "atras" and it.get("_mascaras"):
        camada = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        colar(camada, t2, x, y)
        camada.putalpha(ImageChops.multiply(camada.getchannel("A"), _mascara(it, extra, W, H)))
        img.alpha_composite(camada)
    else:
        colar(img, t2, x, y)


def camada(itens, W, H, dur, fps, pasta):
    """Sequência de PNGs transparentes (concat do ffmpeg). Só desenha quando algo muda."""
    pasta = Path(pasta)
    ordem = sorted(range(len(itens)), key=lambda k: ORDEM.get(itens[k]["tipo"], 3))
    n = max(1, int(round(dur * fps)))
    seq = []
    for q in range(n):
        t = (q + 0.5) / fps
        chave = tuple((k, st) for k in ordem if (st := estado(itens[k], t, fps)) is not None)
        if seq and seq[-1][0] == chave:
            seq[-1][1] += 1
        else:
            seq.append([chave, 1])
    cache, linhas = {}, ["ffconcat version 1.0"]
    for chave, nq in seq:
        if chave not in cache:
            img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for k, st in chave:
                desenhar_item(img, itens[k], st, W, H, fps)
            p = pasta / ("g_%05d.png" % len(cache))
            img.save(p, compress_level=1)
            cache[chave] = p
        linhas += ["file '%s'" % cache[chave], "duration %.6f" % (nq / fps)]
    linhas.append("file '%s'" % cache[seq[-1][0]])
    lista = pasta / "camada.ffconcat"
    lista.write_text("\n".join(linhas) + "\n")
    print("camada gráfica: %d quadros diferentes em %d" % (len(cache), n))
    return lista


def amostra_icones(saida, tam=180):
    """Folha com todos os ícones (para escolher)."""
    cols = 7
    linhas_n = math.ceil(len(ICONES) / cols)
    W, H = cols * (tam + 60), linhas_n * (tam + 110)
    img = Image.new("RGBA", (W, H), TINTA + (255,))
    d = ImageDraw.Draw(img)
    f = fonte(30, "Demi Bold")
    for i, n in enumerate(ICONES):
        x, y = (i % cols) * (tam + 60) + 30, (i // cols) * (tam + 110) + 25
        img.alpha_composite(icone_img(n, tam), (x, y))
        d.text((x + tam / 2 - medir(n, f) / 2, y + tam + 15), n, font=f, fill=CLARO)
    img.convert("RGB").save(saida, quality=92)


if __name__ == "__main__":
    import sys
    amostra_icones(sys.argv[1] if len(sys.argv) > 1 else "icones.jpg")
