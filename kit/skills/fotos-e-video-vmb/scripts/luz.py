#!/usr/bin/env python3
"""Ajuste leve de luz, "tudo normal": a pessoa fica como ela é, só com a luz certa.

Uso:
  PY luz.py FOTO SAIDA.jpg [--girar G] [--branco pessoas|fundo|nenhum] [--antes-depois FOLHA.jpg]

O que faz, nesta ordem:
1. Endireita pelo EXIF, converte para sRGB e gira G graus se pedido (positivo = anti-horário), cortando a
   borda que sobra. Decida o giro por uma linha reta da cena (parede, porta, coluna), nunca por gente ou planta.
2. Rostos e pessoas pelo Apple Vision.
3. Luz pela pele: pele abaixo de L* 50 sobe em direção a 56; acima de 72 desce um pouco; entre 50 e 72 não mexe.
   (L* é a claridade de 0 a 100.) Sem rosto achado, a luz não mexe.
4. Balanço de branco: mede o branco nas roupas brancas das pessoas (--branco pessoas, padrão) ou no que é
   branco fora delas (--branco fundo, para camisa colorida). Corrige só metade da dominante, no máximo 4.
5. Brilho de flash na pele (testa, nariz): reduz pela metade, sem mexer em olhos e boca.
6. Claridade leve (contraste de média escala), mais fraca no rosto; ruído de cor reduzido.
7. Nitidez de saída só nas bordas, fora da pele.

Não alisa pele, não afina, não muda corpo, rosto, expressão nem fundo. Salva JPEG 95, sRGB, SEM EXIF.
--antes-depois grava uma folha com a foto inteira antes e depois e o rosto em zoom, para conferir.
Critérios aprendidos no retoque de fotos de eventos e nas redes da VMB.
"""
import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _kit as K  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


def girar(im, g):
    if abs(g) < 0.05:
        return im
    W, H = im.size
    r = im.rotate(g, resample=Image.BICUBIC, expand=False)
    a = np.radians(abs(g))
    c, s = np.cos(a), np.sin(a)
    k = min(W / (W * c + H * s), H / (W * s + H * c))  # maior retângulo sem borda, mesma proporção
    w, h = int(W * k), int(H * k)
    return r.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h))


def filtrar_rostos(rostos, pessoas, lab):
    """Descarta 'rosto' em letreiro, quadro ou reflexo: pequeno, fora da faixa das cabeças, ou fora de pessoa
    e sem cor de pele."""
    if not rostos:
        return []
    med = np.median([r["bbox"][3] for r in rostos])
    ym = np.median([r["bbox"][1] for r in rostos])

    def em_pessoa(r):
        x, y, w, h = map(int, r["bbox"])
        if w <= 0 or h <= 0:
            return False
        if pessoas is not None and pessoas[max(y, 0):y + h, max(x, 0):x + w].mean() > 0.5:
            return True
        c = lab[max(y + h // 3, 0):y + 2 * h // 3, max(x + w // 4, 0):x + 3 * w // 4]
        return c.size > 0 and float(np.median(c[..., 1])) > 5 and float(np.median(c[..., 2])) > 5

    return [r for r in rostos if r["bbox"][3] > 0.6 * med and abs(r["bbox"][1] - ym) < 2.5 * med and em_pessoa(r)]


def guided(I, p, r, eps):
    mI = cv2.boxFilter(I, -1, (r, r))
    mp = cv2.boxFilter(p, -1, (r, r))
    a = (cv2.boxFilter(I * p, -1, (r, r)) - mI * mp) / (cv2.boxFilter(I * I, -1, (r, r)) - mI * mI + eps)
    b = mp - a * mI
    return cv2.boxFilter(a, -1, (r, r)) * I + cv2.boxFilter(b, -1, (r, r))


def mascara_rosto(shape, rostos, cabeca=True):
    """Elipse do rosto; com cabeca=True, puxada para cima para pegar testa e alto da cabeça."""
    m = np.zeros(shape, np.float32)
    for r in rostos:
        x, y, w, h = r["bbox"]
        cx, cy = x + w / 2, y + h * (0.38 if cabeca else 0.5)
        cv2.ellipse(m, (int(cx), int(cy)), (int(w * 0.62), int(h * (0.95 if cabeca else 0.62))), 0, 0, 360, 1, -1)
    sig = max(3, np.median([r["bbox"][2] for r in rostos]) * 0.06) if rostos else 3
    return cv2.GaussianBlur(m, (0, 0), sig)


def mascara_olhos_boca(shape, rostos):
    m = np.zeros(shape, np.uint8)
    for r in rostos:
        for k in ("olho_esq", "olho_dir", "sobr_esq", "sobr_dir", "labios"):
            pts = np.array(r.get(k) or [], np.int32)
            if len(pts) >= 3:
                cv2.fillPoly(m, [cv2.convexHull(pts)], 1)
    m = cv2.dilate(m, np.ones((9, 9), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)


def ajustar(im, branco="pessoas"):
    rel = {}
    rostos = K.ler_rostos(im)
    pessoas = K.mascara_pessoa(im) if rostos is not None else None
    if rostos is None:
        K.aviso("detector de rostos indisponível (precisa do Mac): só balanço de branco, claridade e nitidez")
        rostos = []
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)  # L de 0 a 100; a e b em unidades Lab
    rostos = filtrar_rostos(rostos, pessoas, lab)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    H, W = L.shape
    rosto = mascara_rosto(L.shape, rostos)
    rosto_estrito = mascara_rosto(L.shape, rostos, cabeca=False)
    protege = mascara_olhos_boca(L.shape, rostos)
    rel["rostos"] = len(rostos)

    # 3. luz pela pele
    pele = []
    for r in rostos:
        x, y, w, h = map(int, r["bbox"])
        reg = L[max(y + int(h * .35), 0):y + int(h * .75), max(x + int(w * .25), 0):x + int(w * .75)]
        if reg.size:
            pele.append(float(np.median(reg)))
    ev = 0.0
    if pele:
        lp = float(np.median(pele))
        if lp < 50:
            ev = np.log2((56 - (56 - lp) * 0.3) / lp) * 1.6
        elif lp > 72:
            ev = -np.log2(lp / 70) * 1.2
        rel["pele_L"] = round(lp, 1)
    if ev:
        Y = ((L + 16) / 116) ** 3
        Y = np.clip(Y * 2 ** ev, 0, None)
        Y = Y / (1 + np.maximum(Y - 0.85, 0) * 1.5)  # ombro: o branco não estoura
        L = np.clip(116 * np.cbrt(Y) - 16, 0, 100)
    rel["luz_ev"] = round(float(ev), 2)

    # 4. balanço de branco (metade da dominante, no máximo 4)
    if branco != "nenhum":
        if branco == "fundo" or pessoas is None:
            fora = (pessoas < 0.1) if pessoas is not None else np.ones_like(L, bool)
            br = fora & (L > 80) & (np.abs(A) < 8) & (np.abs(B) < 14)
        else:
            br = (pessoas > 0.5) & (L > 80) & (np.abs(A) < 8) & (np.abs(B) < 12) & (rosto < 0.1)
        if br.sum() > 2000:
            da, db = float(A[br].mean()), float(B[br].mean())
            ca, cb = np.clip(-da / 2, -4, 4), np.clip(-db / 2, -4, 4)
            peso = np.clip(L / 100, 0.35, 1)  # mais nos claros, menos nas sombras
            A = A + ca * peso
            B = B + cb * peso
            rel["branco_corrigido_ab"] = [round(float(ca), 2), round(float(cb), 2)]
        else:
            rel["branco_corrigido_ab"] = "sem branco suficiente para medir"

    # 5. brilho de flash na pele: o que passa da base suave do rosto vira metade
    if rostos:
        base = cv2.GaussianBlur(L, (0, 0), max(4, np.median([r["bbox"][2] for r in rostos]) * 0.09))
        excesso = np.clip(L - base - 3, 0, None) * np.clip((L - 62) / 12, 0, 1)
        excesso = cv2.GaussianBlur(excesso, (0, 0), 2)
        tira = 0.5 * excesso * rosto * (1 - protege)
        L = L - tira
        sa, sb = cv2.GaussianBlur(A, (0, 0), 6), cv2.GaussianBlur(B, (0, 0), 6)
        f = np.clip(tira / 8, 0, 0.6)  # o brilho é sem cor: devolve a cor da pele em volta
        A = A * (1 - f) + sa * f
        B = B * (1 - f) + sb * f

    # 6. claridade leve (mais fraca no rosto) e ruído de cor
    Ln = (L / 100).astype(np.float32)
    base = guided(Ln, Ln, 31, 0.004)
    forca = 0.18 * (1 - 0.75 * rosto_estrito)
    L = np.clip((base + (Ln - base) * (1 + forca)) * 100, 0, 100)
    L, A, B = (np.asarray(c, np.float32) for c in (L, A, B))
    A = cv2.bilateralFilter(A, 7, 3, 5)
    B = cv2.bilateralFilter(B, 7, 3, 5)

    # 7. nitidez de saída só nas bordas, fora da pele do rosto
    bl = cv2.GaussianBlur(L, (0, 0), 1.0)
    borda = cv2.GaussianBlur(np.clip(np.abs(cv2.Laplacian(cv2.GaussianBlur(L, (0, 0), 1.5), cv2.CV_32F)) / 6, 0, 1),
                             (0, 0), 1.5)
    L = np.clip(L + (L - bl) * 0.45 * borda * (1 - 0.6 * rosto_estrito * (1 - protege)), 0, 100)

    out = cv2.cvtColor(np.dstack([L, A, B]).astype(np.float32), cv2.COLOR_LAB2RGB)
    out = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
    return out, rostos, rel


def antes_depois(antes, depois, rostos, caminho):
    """Foto inteira antes e depois, e o rosto maior em zoom (antes | depois)."""
    alt = 700
    k = alt / antes.height
    a = antes.convert("RGB").resize((round(antes.width * k), alt), Image.LANCZOS)
    d = depois.convert("RGB").resize(a.size, Image.LANCZOS)
    pecas = [a, d]
    if rostos:
        x, y, w, h = max(rostos, key=lambda r: r["bbox"][2] * r["bbox"][3])["bbox"]
        caixa = (int(max(x - w * 0.4, 0)), int(max(y - h * 0.4, 0)), int(min(x + w * 1.4, antes.width)),
                 int(min(y + h * 1.4, antes.height)))
        for im in (antes, depois):
            z = im.convert("RGB").crop(caixa)
            pecas.append(z.resize((round(z.width * alt / z.height), alt), Image.LANCZOS))
    W = sum(p.width for p in pecas) + 20 * (len(pecas) + 1)
    f = Image.new("RGB", (W, alt + 40), (247, 249, 250))
    x = 20
    for p in pecas:
        f.paste(p, (x, 20))
        x += p.width + 20
    dr = ImageDraw.Draw(f)
    try:
        fn = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
    except Exception:
        fn = ImageFont.load_default()
    x = 20
    for i, p in enumerate(pecas):
        rotulo = "antes" if i % 2 == 0 else "depois"
        dr.rectangle([x, 20, x + 16 + dr.textlength(rotulo, font=fn), 60], fill=(17, 26, 33))
        dr.text((x + 8, 24), rotulo, font=fn, fill=(255, 255, 255))
        x += p.width + 20
    K.salvar_jpeg(f, caminho, 88)


def main():
    a = argparse.ArgumentParser(description='Ajuste leve de luz, "tudo normal".')
    a.add_argument("foto")
    a.add_argument("saida")
    a.add_argument("--girar", type=float, default=0.0)
    a.add_argument("--branco", choices=["pessoas", "fundo", "nenhum"], default="pessoas")
    a.add_argument("--antes-depois")
    o = a.parse_args()
    if K.mesmo_arquivo(o.foto, o.saida):
        sys.exit("A saída não pode ser o próprio arquivo de entrada: o original fica intacto.")
    if not o.saida.lower().endswith((".jpg", ".jpeg")):
        sys.exit("A saída precisa ser .jpg")
    im = girar(K.abrir(o.foto).convert("RGB"), o.girar)
    out, rostos, rel = ajustar(im, o.branco)
    K.salvar_jpeg(out, o.saida, 95)
    if o.antes_depois:
        antes_depois(im, out, rostos, o.antes_depois)
    sobra = K.tem_metadados(o.saida)
    print("%s: %s · metadados: %s" % (Path(o.saida).name, rel, ", ".join(sobra) if sobra else "nenhum (sem EXIF e sem GPS)"))


if __name__ == "__main__":
    main()
