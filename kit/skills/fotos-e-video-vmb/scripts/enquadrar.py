#!/usr/bin/env python3
"""Recorta uma foto nos formatos de redes e slides, enquadrada no rosto, e monta a folha de conferência.

Uso:
  PY enquadrar.py FOTO PASTA_SAIDA [--so 4x5,1x1,9x16] [--rosto N | --grupo | --foco X,Y]
                  [--olhos 0.36] [--zoom 1.0] [--aparar PX]

Formatos (--so):
  4x5   1080 x 1350   feed do Instagram (o principal)
  1x1   1080 x 1080   feed quadrado
  9x16  1080 x 1920   Stories e Reels
  3x4   1080 x 1440   como a grade do perfil mostra
  3x2   1200 x 800    LinkedIn na horizontal
  16x9  1920 x 1080   slide

Como enquadra:
- Endireita pelo EXIF e converte para sRGB.
- Acha os rostos com o Apple Vision. Rosto principal = o maior; --rosto N escolhe outro (a lista sai na tela);
  --grupo centra no grupo; --foco X,Y (pixels ou %) manda no centro quando não há rosto.
- Linha dos olhos a 36% do alto (--olhos) e rosto no centro na horizontal. --zoom > 1 aperta o quadro.
- --aparar PX tira PX dos DOIS lados antes de recortar (para tirar um poste da borda sem deslocar a pessoa).
- Só usa pixels da foto: nunca estende parede nem inventa fundo. No --grupo, o formato em que o grupo
  não cabe vira cartão: a foto inteira sobre o marinho da VMB.
- Saída: JPEG 92, sRGB, SEM EXIF (some a localização GPS e o modelo do aparelho).
- Avisa: foto pequena (vai ampliar), rosto encostado na borda, pessoa que mal aparece, rosto nas faixas
  que o Instagram cobre no 9:16.
- `<nome> - _conferencia.jpg`: os formatos lado a lado, com o corte da grade do perfil (3:4) no 4:5 e as
  faixas que o Instagram cobre no 9:16 (alto 250 px, baixo 450 px, direita 130 px).
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _kit as K  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

FORMATOS = {"4x5": (1080, 1350), "1x1": (1080, 1080), "9x16": (1080, 1920), "3x4": (1080, 1440),
            "3x2": (1200, 800), "16x9": (1920, 1080)}
MARINHO = (17, 26, 33)
COBERTO_9x16 = {"alto": 250, "baixo": 450, "direita": 130}


def fonte(tam):
    for c in ["/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"]:
        try:
            return ImageFont.truetype(c, tam)
        except Exception:
            pass
    return ImageFont.load_default()


def ponto(txt, W, H):
    p = [x.strip() for x in re.split(r"[,; ]+", txt) if x.strip()]
    f = lambda v, t: float(v[:-1]) / 100 * t if v.endswith("%") else float(v)  # noqa: E731
    return f(p[0], W), f(p[1], H)


def centro_olhos(r):
    pts = (r.get("olho_esq") or []) + (r.get("olho_dir") or [])
    if pts:
        return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    x, y, w, h = r["bbox"]
    return x + w / 2, y + h * 0.4


def recorte(W, H, ax, ay, fx, fy, olhos=0.36, zoom=1.0):
    """Maior retângulo ax:ay dentro da foto, com (fx, fy) no centro na horizontal e a `olhos` do alto."""
    if W / H > ax / ay:
        h, w = H, H * ax / ay
    else:
        w, h = W, W * ay / ax
    w, h = w / zoom, h / zoom
    x0 = min(max(fx - w / 2, 0), W - w)
    y0 = min(max(fy - h * olhos, 0), H - h)
    return int(round(x0)), int(round(y0)), int(round(x0 + w)), int(round(y0 + h))


def contem(box, r, folga=0.25):
    x, y, w, h = r["bbox"]
    return (x - w * folga >= box[0] and x + w * (1 + folga) <= box[2] and y - h * folga >= box[1]
            and y + h * (1 + folga) <= box[3])


def cartao(im, tam, margem=0.07):
    """A foto inteira sobre o marinho, sem inventar fundo."""
    W, H = tam
    c = Image.new("RGB", tam, MARINHO)
    k = min(W * (1 - 2 * margem) / im.width, H * (1 - 2 * margem) / im.height)
    f = im.convert("RGB").resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c.paste(f, ((W - f.width) // 2, (H - f.height) // 2))
    return c


def salvar(im, tam, caminho):
    if im.width < tam[0]:
        K.aviso("%s ampliada de %d para %d px de largura (perde nitidez)" % (Path(caminho).name, im.width, tam[0]))
    out = im.convert("RGB").resize(tam, Image.LANCZOS) if im.size != tam else im.convert("RGB")
    out = out.filter(ImageFilter.UnsharpMask(radius=0.8, percent=40, threshold=2))
    K.salvar_jpeg(out, caminho, 92)
    return out


def folha(saidas, caminho):
    alt = 900
    pecas = []
    f = fonte(26)
    for nome, im in saidas:
        k = alt / im.height
        p = im.resize((round(im.width * k), alt), Image.LANCZOS).convert("RGB")
        d = ImageDraw.Draw(p, "RGBA")
        if nome == "4x5":  # a grade do perfil (3:4) corta um pouco dos lados do 4:5
            gw = p.height * 3 / 4
            x0 = (p.width - gw) / 2
            d.rectangle([0, 0, x0, p.height], fill=(0, 0, 0, 120))
            d.rectangle([x0 + gw, 0, p.width, p.height], fill=(0, 0, 0, 120))
        if nome.startswith("9x16") and "cartao" not in nome:  # faixas cobertas pelos botões e textos do app
            s = p.height / 1920
            d.rectangle([0, 0, p.width, COBERTO_9x16["alto"] * s], fill=(255, 60, 60, 70))
            d.rectangle([0, p.height - COBERTO_9x16["baixo"] * s, p.width, p.height], fill=(255, 60, 60, 70))
            d.rectangle([p.width - COBERTO_9x16["direita"] * s, COBERTO_9x16["alto"] * s, p.width,
                         p.height - COBERTO_9x16["baixo"] * s], fill=(255, 60, 60, 50))
        d.rectangle([0, 0, 16 + d.textlength(nome, font=f), 44], fill=(17, 26, 33, 200))
        d.text((8, 8), nome.replace("x", ":", 1) if "cartao" not in nome else nome, font=f, fill=(255, 255, 255, 255))
        pecas.append(p)
    larg = sum(p.width for p in pecas) + 24 * (len(pecas) + 1)
    fl = Image.new("RGB", (larg, alt + 48), (247, 249, 250))
    x = 24
    for p in pecas:
        fl.paste(p, (x, 24))
        x += p.width + 24
    K.salvar_jpeg(fl, caminho, 88)


def main():
    a = argparse.ArgumentParser(description="Recorta a foto nos formatos, centrada no rosto.")
    a.add_argument("foto")
    a.add_argument("saida")
    a.add_argument("--so", default="4x5,1x1,9x16")
    a.add_argument("--rosto", type=int)
    a.add_argument("--grupo", action="store_true")
    a.add_argument("--foco")
    a.add_argument("--olhos", type=float, default=0.36)
    a.add_argument("--zoom", type=float, default=1.0)
    a.add_argument("--aparar", type=int, default=0)
    o = a.parse_args()
    for n in o.so.split(","):
        if n not in FORMATOS:
            sys.exit("Formato desconhecido: %s (tem: %s)" % (n, ", ".join(FORMATOS)))
    pasta = Path(o.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    im = K.abrir(o.foto).convert("RGB")
    if o.aparar:
        if 2 * o.aparar >= im.width - 100:
            sys.exit("--aparar grande demais para a largura da foto (%d px)" % im.width)
        im = im.crop((o.aparar, 0, im.width - o.aparar, im.height))
        print("aparados %d px de cada lado (a pessoa continua no centro)" % o.aparar)
    W, H = im.size

    rostos = []
    if o.foco:
        fx, fy = ponto(o.foco, W, H)
        fonte_foco = "foco manual"
    else:
        rs = K.ler_rostos(im)
        if rs is None:
            K.aviso("detector de rostos indisponível (precisa do Mac); use --foco X,Y")
            rs = []
        if rs:  # descarta "rosto" muito menor que o maior (logo, quadro na parede, reflexo)
            hmax = max(r["bbox"][3] for r in rs)
            rs = [r for r in rs if r["bbox"][3] >= 0.4 * hmax]
        rostos = sorted(rs, key=lambda r: r["bbox"][0])
        for i, r in enumerate(rostos):
            print("  rosto %d: caixa %s" % (i, [round(v) for v in r["bbox"]]))
        if not rostos:
            fx, fy = W / 2, H * 0.4
            fonte_foco = "nenhum rosto achado: centro da foto (use --foco X,Y)"
        elif o.grupo:
            cs = [centro_olhos(r) for r in rostos]
            fx = (min(c[0] for c in cs) + max(c[0] for c in cs)) / 2
            fy = min(c[1] for c in cs)
            fonte_foco = "%d rosto(s), centrado no grupo" % len(rostos)
        else:
            if o.rosto is not None and not 0 <= o.rosto < len(rostos):
                sys.exit("--rosto %d não existe (são %d rostos, de 0 a %d)" % (o.rosto, len(rostos), len(rostos) - 1))
            r = rostos[o.rosto] if o.rosto is not None else max(rostos, key=lambda r: r["bbox"][2] * r["bbox"][3])
            fx, fy = centro_olhos(r)
            rostos = [r]
            fonte_foco = "rosto %s" % [round(v) for v in r["bbox"]]
    print("foto %dx%d · %s · foco (%.0f, %.0f)" % (W, H, fonte_foco, fx, fy))

    base = Path(o.foto).stem
    saidas = []
    for nome in o.so.split(","):
        tam = FORMATOS[nome]
        box = recorte(W, H, tam[0], tam[1], fx, fy, o.olhos, o.zoom)
        caminho = pasta / ("%s - %s.jpg" % (base, nome))
        if o.grupo and rostos and not all(contem(box, r) for r in rostos):
            c = cartao(im, tam)
            caminho = pasta / ("%s - %s (cartao).jpg" % (base, nome))
            K.salvar_jpeg(c, caminho, 92)
            saidas.append((nome + " cartao", c))
            print("%s: o grupo não cabe sem cortar gente; saiu como cartão (foto inteira sobre o marinho) -> %s"
                  % (nome, caminho.name))
            continue
        out = salvar(im.crop(box), tam, caminho)
        saidas.append((nome, out))
        bw, bh = box[2] - box[0], box[3] - box[1]
        print("%s: recorte %s (%dx%d) -> %s" % (nome, list(box), bw, bh, caminho.name))
        for r in rostos[:1] if not o.grupo else []:
            x, y, w, h = r["bbox"]
            cx = (x + w / 2 - box[0]) / bw
            if abs(cx - 0.5) > 0.12:
                K.aviso("%s: o rosto ficou fora do centro (%.0f%% da largura) porque encosta na borda da foto. "
                        "Não se inventa fundo: troque a foto ou use outro formato." % (nome, cx * 100))
            if h / bh < 0.06:
                K.aviso("%s: a pessoa mal aparece (rosto = %.0f%% da altura). Aperte com --zoom 1.5 ou troque a foto."
                        % (nome, 100 * h / bh))
            if nome == "9x16":
                s = tam[1] / bh
                y0, y1 = (y - box[1]) * s, (y + h - box[1]) * s
                if y0 < COBERTO_9x16["alto"] or y1 > tam[1] - COBERTO_9x16["baixo"]:
                    K.aviso("9x16: o rosto cai numa faixa que o Instagram cobre. Ajuste --olhos (ex.: 0.40).")
        if K.tem_metadados(caminho):
            sys.exit("ERRO: %s saiu com metadados" % caminho)
    folha(saidas, pasta / ("%s - _conferencia.jpg" % base))
    print("sem EXIF e sem GPS em todos os arquivos · conferência: %s - _conferencia.jpg" % base)


if __name__ == "__main__":
    main()
