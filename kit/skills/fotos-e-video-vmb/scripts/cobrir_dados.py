#!/usr/bin/env python3
"""Cobre dados num print ou numa foto de tela (mosaico forte ou tarja) e confere, lendo o texto de novo (OCR),
que nada ficou legível.

Uso:
  PY cobrir_dados.py ENTRADA SAIDA [opções]
  PY cobrir_dados.py --ler IMAGEM          lista o texto que o Mac lê na imagem, com as coordenadas

O que cobrir (dá para juntar várias):
  --regiao X0,Y0,X1,Y1   retângulo em pixels da imagem, ou em % (ex.: 5%,40%,95%,70%). Repita para várias.
  --auto numeros         toda linha de texto com algum algarismo (valor, CPF, telefone, data, apólice)
  --auto tudo            toda linha de texto lida na imagem
  --padrao REGEX         toda linha que contenha esse texto (nome de cliente, e-mail, "@"). Repita para vários.
  --manter REGEX         no modo --auto, deixa à mostra a linha que for EXATAMENTE esse texto
                         (ex.: títulos de coluna "Nome|Status|Prêmio"). Nunca use para linha com dado.

Como cobrir:
  --estilo mosaico|tarja padrão: mosaico (quadrados grandes + desfoque). Tarja: bloco liso na cor --cor.
  --cor HEX              cor da tarja (padrão #DCE3E8, a linha da marca)
  --bloco N              lado do quadradinho do mosaico, em px. Padrão: automático, nunca menor que a letra.
  --margem N             folga em volta de cada área, em px. Padrão: automático.
  --proteger-pessoa      em foto: o mosaico não passa por cima de quem está na foto (tela atrás da cabeça).
                         Usa o recorte de pessoas do Mac. Confira a borda do cabelo na folha.

Conferência (ligada por padrão; precisa do Mac):
  lê de novo o texto da imagem coberta e falha (código 3) se sobrou algo legível numa área coberta
  ou se um número que devia sumir ainda aparece em qualquer lugar da imagem.
  --folha ARQ            folha de conferência: áreas cobertas em ciano, o que sobrou em vermelho
  --sem-conferencia      pula a leitura (não recomendado)

A saída nunca sobrescreve a entrada e sai sem EXIF (sem GPS e sem dados do aparelho).
"""
import argparse
import math
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _kit as K  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

CIANO = (18, 182, 211)
VERMELHO = (224, 60, 60)


def num(v, total):
    v = v.strip()
    if v.endswith("%"):
        return float(v[:-1]) / 100 * total
    return float(v)


def ler_regiao(txt, W, H):
    p = [x for x in re.split(r"[,; ]+", txt.strip()) if x]
    if len(p) != 4:
        sys.exit("Região inválida: %s (use X0,Y0,X1,Y1)" % txt)
    x0, y0, x1, y1 = num(p[0], W), num(p[1], H), num(p[2], W), num(p[3], H)
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    return [max(0, x0), max(0, y0), min(W, x1), min(H, y1)]


def area(b):
    return max(0, b[2] - b[0]) * max(0, b[3] - b[1])


def inter(a, b):
    return area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])


def alnum(t):
    return re.sub(r"[^0-9A-Za-zÀ-ÿ]", "", t)


def digitos(t):
    return re.sub(r"\D", "", t)


def escolher_linhas(linhas, auto, padroes, manter):
    """Linhas lidas que devem ser cobertas."""
    out = []
    for ln in linhas:
        t = ln["texto"].strip()
        if not alnum(t):
            continue
        por_padrao = any(re.search(p, t, re.I) for p in padroes)
        por_auto = False
        if auto == "tudo":
            por_auto = True
        elif auto == "numeros":
            por_auto = bool(re.search(r"\d", t))
        if por_auto and any(re.fullmatch(m, t, re.I) for m in manter):
            por_auto = False
        if por_auto or por_padrao:
            out.append(ln)
    return out


def montar_areas(regioes, linhas_cobrir, linhas_todas, W, H, bloco, margem):
    """Cada área: caixa em px e tamanho do bloco do mosaico (nunca menor que a letra que está embaixo)."""
    areas = []
    for ln in linhas_cobrir:
        x0, y0, x1, y1 = ln["caixa"]
        h = max(y1 - y0, 6)
        m = margem if margem is not None else max(4, 0.35 * h)
        b = bloco or max(8, round(0.9 * h))
        areas.append({"caixa": [max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)],
                      "bloco": b, "origem": "texto"})
    for r in regioes:
        m = margem or 0
        cx = [max(0, r[0] - m), max(0, r[1] - m), min(W, r[2] + m), min(H, r[3] + m)]
        # a maior letra que o Mac leu dentro da região manda no tamanho do bloco
        alturas = [l["caixa"][3] - l["caixa"][1] for l in linhas_todas
                   if inter(l["caixa"], cx) > 0.5 * max(area(l["caixa"]), 1)]
        b = bloco or max(12, round(min(cx[2] - cx[0], cx[3] - cx[1]) / 4), round(0.9 * max(alturas or [0])))
        areas.append({"caixa": cx, "bloco": b, "origem": "regiao"})
    return [a for a in areas if area(a["caixa"]) >= 4]


def cobrir(im, areas, estilo, cor, pessoa=None):
    """pessoa: máscara (0 a 1) de quem está na foto; onde ela é 1, a foto original volta por cima."""
    original = im
    im = im.copy()
    for a in areas:
        x0, y0, x1, y1 = [int(round(v)) for v in a["caixa"]]
        w, h = x1 - x0, y1 - y0
        if w < 2 or h < 2:
            continue
        if estilo == "tarja":
            ImageDraw.Draw(im).rectangle([x0, y0, x1 - 1, y1 - 1], fill=cor)
            continue
        b = max(4, int(a["bloco"]))
        pedaco = im.crop((x0, y0, x1, y1))
        pequeno = pedaco.resize((max(1, math.ceil(w / b)), max(1, math.ceil(h / b))), Image.BOX)
        grosso = pequeno.resize((w, h), Image.NEAREST).filter(ImageFilter.GaussianBlur(b * 0.12))
        im.paste(grosso, (x0, y0))
    if pessoa is not None:
        m = Image.fromarray((pessoa > 0.5).astype("uint8") * 255).filter(ImageFilter.GaussianBlur(1.5))
        im = Image.composite(original, im, m)
    return im


def conferir(im, areas, sensiveis):
    """Lê o texto da imagem coberta. Devolve (problemas, linhas lidas) ou (None, None) sem o Mac."""
    lidas = K.ler_texto(im)
    if lidas is None:
        return None, None
    numeros = {d for s in sensiveis for d in re.findall(r"\d{3,}", digitos(s))}
    textos = {alnum(s).lower() for s in sensiveis if len(alnum(s)) >= 4}
    problemas = []
    for ln in lidas:
        t = ln["texto"].strip()
        a = alnum(t)
        if len(a) < 2:
            continue
        dentro = any(inter(ln["caixa"], ar["caixa"]) >= 0.3 * max(area(ln["caixa"]), 1) for ar in areas)
        if dentro:
            problemas.append(("legível numa área coberta", ln))
            continue
        d = digitos(t)
        if (d and any(n in d for n in numeros)) or a.lower() in textos:
            problemas.append(("dado que devia sumir aparece fora das áreas", ln))
    return problemas, lidas


def folha(im, areas, problemas, caminho):
    f = im.convert("RGB")
    d = ImageDraw.Draw(f)
    lw = max(2, round(max(f.size) / 500))
    for a in areas:
        d.rectangle([int(v) for v in a["caixa"]], outline=CIANO, width=lw)
    for _, ln in problemas or []:
        d.rectangle([int(v) for v in ln["caixa"]], outline=VERMELHO, width=lw + 1)
    K.salvar_jpeg(f, caminho, 88)


def main():
    ap = argparse.ArgumentParser(description="Cobre dados em print ou foto de tela e confere por OCR.")
    ap.add_argument("entrada", nargs="?")
    ap.add_argument("saida", nargs="?")
    ap.add_argument("--ler", metavar="IMAGEM")
    ap.add_argument("--regiao", action="append", default=[])
    ap.add_argument("--auto", choices=["numeros", "tudo"])
    ap.add_argument("--padrao", action="append", default=[])
    ap.add_argument("--manter", action="append", default=[])
    ap.add_argument("--estilo", choices=["mosaico", "tarja"], default="mosaico")
    ap.add_argument("--cor", default="#DCE3E8")
    ap.add_argument("--bloco", type=int)
    ap.add_argument("--margem", type=float)
    ap.add_argument("--folha")
    ap.add_argument("--proteger-pessoa", action="store_true")
    ap.add_argument("--sem-conferencia", action="store_true")
    o = ap.parse_args()

    if o.ler:
        im = K.abrir(o.ler)
        linhas = K.ler_texto(im)
        if linhas is None:
            sys.exit("Leitura de texto indisponível (precisa do Mac).")
        print("%s: %d x %d px, %d linhas de texto" % (Path(o.ler).name, im.width, im.height, len(linhas)))
        for ln in linhas:
            print("  [%s] %s" % (",".join(str(int(round(v))) for v in ln["caixa"]), ln["texto"]))
        return

    if not o.entrada or not o.saida:
        ap.error("informe ENTRADA e SAIDA (ou use --ler IMAGEM)")
    if K.mesmo_arquivo(o.entrada, o.saida):
        sys.exit("A saída não pode ser o próprio arquivo de entrada: o original fica intacto.")
    if not (o.regiao or o.auto or o.padrao):
        ap.error("diga o que cobrir: --regiao, --auto ou --padrao")

    im = K.abrir(o.entrada)
    W, H = im.size
    regioes = [ler_regiao(r, W, H) for r in o.regiao]
    precisa_ler = bool(o.auto or o.padrao) or not o.sem_conferencia
    linhas = K.ler_texto(im) if precisa_ler else []
    if linhas is None:
        if o.auto or o.padrao:
            sys.exit("--auto e --padrao precisam da leitura de texto do Mac (Apple Vision). Use --regiao.")
        linhas = []
    cobrir_ln = escolher_linhas(linhas, o.auto, o.padrao, o.manter)
    areas = montar_areas(regioes, cobrir_ln, linhas, W, H, o.bloco, o.margem)
    cor = tuple(int(o.cor.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    if im.mode == "RGBA":
        cor = cor + (255,)
    pessoa = None
    if o.proteger_pessoa:
        pessoa = K.mascara_pessoa(im)
        if pessoa is None:
            sys.exit("--proteger-pessoa precisa do recorte de pessoas do Mac (Apple Vision).")
    saida = cobrir(im, areas, o.estilo, cor, pessoa)
    K.salvar(saida, o.saida)
    print("Cobertas %d áreas (%d por texto lido, %d por região) com %s -> %s" % (
        len(areas), sum(a["origem"] == "texto" for a in areas), sum(a["origem"] == "regiao" for a in areas),
        o.estilo, o.saida))
    sobra = K.tem_metadados(o.saida)
    print("Metadados: %s" % ("sobrou " + ", ".join(sobra) if sobra else "nenhum (sem EXIF e sem GPS)"))

    if o.sem_conferencia:
        print("Conferência pulada: olhe a imagem com zoom antes de usar.")
        return
    # o que estava embaixo das áreas (para procurar no resultado)
    sensiveis = [l["texto"] for l in cobrir_ln]
    sensiveis += [l["texto"] for l in linhas for r in regioes if inter(l["caixa"], r) > 0.5 * max(area(l["caixa"]), 1)]
    problemas, lidas = conferir(Image.open(o.saida).convert("RGB"), areas, sensiveis)
    if o.folha:
        folha(Image.open(o.saida), areas, problemas, o.folha)
        print("Folha de conferência:", o.folha)
    if problemas is None:
        print("Conferência por leitura de texto indisponível (precisa do Mac): olhe a imagem com zoom.")
        return
    if problemas:
        print("CONFERÊNCIA FALHOU: %d trecho(s) ainda legível(is)." % len(problemas))
        for motivo, ln in problemas:
            print("  - %s em [%s] (%d caracteres)" % (motivo, ",".join(str(int(v)) for v in ln["caixa"]),
                                                     len(alnum(ln["texto"]))))
        print("Aumente a área (--margem), o bloco (--bloco) ou use --estilo tarja, e rode de novo.")
        sys.exit(3)
    fora = len([l for l in lidas if not any(inter(l["caixa"], a["caixa"]) > 0 for a in areas)])
    print("Conferência OK: nada legível nas %d áreas cobertas; %d linha(s) de texto seguem à mostra fora delas." % (
        len(areas), fora))


if __name__ == "__main__":
    main()
