#!/usr/bin/env python3
"""Teste da skill fotos-e-video-vmb, com imagens e vídeo FICTÍCIOS gerados aqui (nenhuma foto real).

Uso:
  PY teste.py PASTA_DE_SAIDA [--sem-video]

O que faz:
  1. Desenha uma tela falsa de sistema (nomes, CPF, telefone e valores inventados) e cobre os dados
     com cobrir_dados.py em três modos (--auto numeros, --auto tudo com --manter, --regiao). A leitura
     de texto confere que nada ficou legível.
  2. Gera uma foto falsa com EXIF e GPS inventados e roda enquadrar.py (--foco) e luz.py. Confere que o
     resultado sai sem EXIF e sem GPS e nos tamanhos certos.
  3. (sem --sem-video, precisa do ffmpeg) Gera 6 s de vídeo com uma tela falsa e voz do Mac, roda
     video_analisar.py e video_editar.py com mosaico, legenda e gráficos, e confere tamanho, duração,
     volume e que o número da tela ficou ilegível.
No fim, imprime OK ou o que falhou. Nada é gravado dentro da skill.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import _kit as K  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

PY = sys.executable
FALHAS = []


def fonte(tam, negrito=False):
    for c in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf" if negrito else "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf"]:
        if os.path.exists(c):
            return ImageFont.truetype(c, tam)
    return ImageFont.load_default()


def checa(cond, msg):
    print(("  ok    " if cond else "  FALHA ") + msg)
    if not cond:
        FALHAS.append(msg)


def rodar(args, **kw):
    t = time.time()
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True, **kw)
    return r, time.time() - t


# ---------------------------------------------------------------- tela falsa

LINHAS = [
    ("Ana Exemplo Souza", "123.456.789-01", "(21) 98765-4321", "R$ 1.234,56", "Ativo"),
    ("Bruno Ficticio Lima", "987.654.321-00", "(11) 91234-5678", "R$ 789,10", "Em análise"),
    ("Carla Modelo Dias", "456.123.789-55", "(31) 99876-1234", "R$ 2.310,00", "Ativo"),
    ("Diego Teste Rocha", "321.654.987-77", "(21) 97654-3210", "R$ 455,90", "Cancelado"),
    ("Elisa Inventada Reis", "159.753.486-20", "(41) 98888-7777", "R$ 3.890,45", "Ativo"),
]
COLUNAS = ["Cliente", "CPF", "Telefone", "Prêmio mensal", "Status"]
XS = [40, 380, 620, 880, 1120]


def tela_falsa(caminho, W=1400, H=720):
    im = Image.new("RGB", (W, H), (247, 249, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 64], fill=(17, 26, 33))
    d.text((40, 18), "Sistema de Exemplo  ·  Carteira", font=fonte(26, True), fill=(255, 255, 255))
    d.text((40, 90), "Clientes ativos", font=fonte(30, True), fill=(22, 35, 47))
    y = 160
    for x, c in zip(XS, COLUNAS):
        d.text((x, y), c, font=fonte(20, True), fill=(107, 122, 134))
    d.line([40, y + 34, W - 40, y + 34], fill=(220, 227, 232), width=2)
    for i, ln in enumerate(LINHAS):
        yy = y + 56 + i * 52
        for x, v in zip(XS, ln):
            d.text((x, yy), v, font=fonte(22), fill=(51, 66, 78))
    d.text((40, H - 60), "Total da carteira: R$ 8.679,01", font=fonte(24, True), fill=(10, 140, 163))
    im.save(caminho)
    return im


def teste_cobrir(pasta):
    print("\n1. Cobrir dados em print (tela falsa)")
    tela = pasta / "tela_falsa.png"
    tela_falsa(tela)
    s = AQUI / "cobrir_dados.py"
    casos = [
        ("numeros", ["--auto", "numeros"]),
        ("tudo_manter", ["--auto", "tudo", "--manter", "Cliente|CPF|Telefone|Prêmio mensal|Status|Clientes ativos"]),
        ("regiao", ["--regiao", "370,200,1100,470", "--regiao", "0,640,100%,100%", "--padrao", "Exemplo|Ficticio|Modelo|Teste|Inventada"]),
        ("tarja", ["--auto", "numeros", "--estilo", "tarja"]),
    ]
    for nome, extra in casos:
        out = pasta / ("tela_coberta_%s.png" % nome)
        r, dt = rodar([PY, s, tela, out, "--folha", pasta / ("tela_folha_%s.jpg" % nome)] + extra)
        print("   ", (r.stdout.strip().splitlines() or [""])[-1])
        checa(r.returncode == 0 and out.exists(), "cobrir_dados %s (%.1f s)" % (nome, dt))
        if r.returncode != 0:
            print(r.stdout[-1500:], r.stderr[-1500:])
    # prova de que a conferência pega o "borrão leve": bloco de 5 px tem que FALHAR (código 3)
    r, _ = rodar([PY, s, tela, pasta / "tela_fraca_de_proposito.png", "--auto", "numeros", "--bloco", "5",
                  "--folha", pasta / "tela_folha_fraca_de_proposito.jpg"])
    if K.ler_texto(Image.new("RGB", (8, 8))) is not None:
        checa(r.returncode == 3, "mosaico fraco de propósito (bloco 5 px) é reprovado pela conferência")
    # conferência independente: nenhum CPF, telefone ou valor inventado pode ser lido no resultado
    for nome in ("numeros", "tudo_manter", "tarja"):
        im = Image.open(pasta / ("tela_coberta_%s.png" % nome)).convert("RGB")
        lidas = K.ler_texto(im)
        if lidas is None:
            print("    (sem o Mac: conferência por leitura pulada)")
            break
        txt = " ".join(l["texto"] for l in lidas)
        dig = re.sub(r"\D", "", txt)
        vaz = [v for ln in LINHAS for v in ln[1:4] if re.sub(r"\D", "", v)[-4:] in dig]
        checa(not vaz, "%s: nenhum número inventado legível (lido: %s)" % (nome, txt[:120]))
    lidas = K.ler_texto(Image.open(pasta / "tela_coberta_tudo_manter.png").convert("RGB")) or []
    nomes = [ln[0] for ln in LINHAS if any(p in " ".join(l["texto"] for l in lidas) for p in ln[0].split()[1:2])]
    checa(not nomes, "tudo_manter: nenhum nome inventado legível; títulos à mostra: %s" % [l["texto"] for l in lidas][:6])


# ---------------------------------------------------------------- foto falsa

def foto_falsa(caminho, W=3000, H=2000):
    """Paisagem desenhada, com um 'personagem' simples (sem rosto real) e EXIF com GPS inventado."""
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([0, y, W, y], fill=(int(40 + 60 * k), int(70 + 50 * k), int(110 + 30 * k)))
    d.rectangle([0, int(H * 0.72), W, H], fill=(70, 60, 50))
    cx = int(W * 0.62)
    d.ellipse([cx - 160, 520, cx + 160, 900], fill=(205, 160, 130))
    d.rectangle([cx - 300, 900, cx + 300, H], fill=(30, 50, 80))
    ex = Image.Exif()
    ex[0x010F] = "Fabricante Ficticio"
    ex[0x0110] = "Modelo Ficticio"
    ex[0x8825] = {1: "S", 2: (22.0, 54.0, 1.0), 3: "W", 4: (43.0, 10.0, 2.0)}
    im.save(caminho, "JPEG", quality=90, exif=ex.tobytes())
    return cx, 700


def teste_foto(pasta):
    print("\n2. Foto (enquadrar e luz)")
    foto = pasta / "foto_falsa.jpg"
    fx, fy = foto_falsa(foto)
    checa("GPS" in K.tem_metadados(foto), "a foto de teste tem GPS inventado (para provar que ele some)")
    out = pasta / "formatos"
    r, dt = rodar([PY, AQUI / "enquadrar.py", foto, out, "--foco", "%d,%d" % (fx, fy), "--so", "4x5,1x1,9x16,16x9"])
    print("   ", r.stdout.strip().replace("\n", "\n    "))
    checa(r.returncode == 0, "enquadrar.py (%.1f s)" % dt)
    if r.returncode != 0:
        print(r.stderr[-1500:])
    tam = {"4x5": (1080, 1350), "1x1": (1080, 1080), "9x16": (1080, 1920), "16x9": (1920, 1080)}
    for nome, wh in tam.items():
        p = out / ("foto_falsa - %s.jpg" % nome)
        ok = p.exists() and Image.open(p).size == wh and not K.tem_metadados(p)
        checa(ok, "%s: %dx%d, sem EXIF e sem GPS" % (nome, wh[0], wh[1]))
    checa((out / "foto_falsa - _conferencia.jpg").exists(), "folha de conferência dos formatos")
    luz = pasta / "foto_falsa_luz.jpg"
    r, dt = rodar([PY, AQUI / "luz.py", foto, luz, "--antes-depois", pasta / "foto_falsa_antes_depois.jpg"])
    print("   ", r.stdout.strip().replace("\n", "\n    "))
    checa(r.returncode == 0 and luz.exists() and not K.tem_metadados(luz), "luz.py sem EXIF e sem GPS (%.1f s)" % dt)
    if r.returncode != 0:
        print(r.stderr[-1500:])


# ---------------------------------------------------------------- vídeo falso

def teste_video(pasta):
    print("\n3. Vídeo (analisar e editar)")
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    if not os.path.exists(ff):
        print("    ffmpeg não encontrado: teste de vídeo pulado (brew install ffmpeg)")
        return
    v = pasta / "video"
    (v / "bruto").mkdir(parents=True, exist_ok=True)
    # quadro: fundo escuro e um "celular" com um número inventado no meio
    q = Image.new("RGB", (1080, 1920), (22, 35, 47))
    d = ImageDraw.Draw(q)
    d.rectangle([240, 700, 840, 1100], fill=(247, 249, 250))
    d.text((290, 760), "Saldo", font=fonte(40, True), fill=(51, 66, 78))
    d.text((290, 840), "R$ 48.215,37", font=fonte(64, True), fill=(17, 26, 33))
    d.text((290, 960), "Conta 30571-8", font=fonte(40), fill=(51, 66, 78))
    q.save(v / "quadro.png")
    fala = "Seguro de vida protege a renda da família. O valor certo depende do custo de vida."
    audio = v / "voz.aiff"
    if shutil.which("say"):
        subprocess.run(["say", "-v", "Luciana", "-o", str(audio), fala], capture_output=True)
    if audio.exists():
        ain = ["-i", str(audio)]
    else:
        ain = ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000"]
    bruto = v / "bruto" / "video_teste.mp4"
    r, _ = rodar([ff, "-v", "error", "-y", "-loop", "1", "-i", v / "quadro.png"] + ain +
                 ["-t", "6", "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", bruto])
    checa(bruto.exists(), "vídeo fictício gerado (6 s)")
    r, dt = rodar([PY, AQUI / "video_analisar.py", bruto])
    print("    " + "\n    ".join(r.stdout.strip().splitlines()[-3:]))
    checa(r.returncode == 0 and (v / "analise" / "relatorio.md").exists(), "video_analisar.py (%.1f s)" % dt)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        return
    srt = v / "analise" / "legenda_rascunho.srt"
    if not srt.exists():  # sem transcrição (fora do macOS 26): legenda escrita à mão
        srt.write_text("1\n00:00:00,300 --> 00:00:02,500\nSeguro de vida protege\n\n"
                       "2\n00:00:02,500 --> 00:00:05,500\na renda da família\n", encoding="utf-8")
    plano = {
        "entrada": "bruto/video_teste.mp4", "saida": "editado/v1-reels.mp4", "formato": "9:16",
        "trechos": [{"de": 0.0, "ate": 3.0}, {"de": 3.0, "ate": 6.0, "zoom": 1.1}],
        "audio": {"lufs": -14}, "sons": True,
        "legenda": {"srt": "analise/legenda_rascunho.srt", "y": 0.78, "destaques": ["renda", "família"]},
        "textos": [{"texto": "Quanto vale a sua renda?", "de": 0, "ate": 2.5, "y": 0.2}],
        "graficos": [
            {"tipo": "numero", "valor": 1200000, "prefixo": "R$", "rotulo": "exemplo fictício", "de": 2.6, "ate": 4.2, "y": 0.22},
            {"tipo": "lista", "itens": ["Filhos", "Renda concentrada"], "de": 4.3, "intervalo": 0.4, "ate": 6, "y": 0.2},
            {"tipo": "icone", "nome": "escudo", "rotulo": "Proteção", "de": 4.3, "ate": 6, "y": 0.66},
        ],
        "borrar": [{"x": 0.2, "y": 0.35, "w": 0.6, "h": 0.23}],
        "capa": 1.0,
    }
    (v / "plano.json").write_text(json.dumps(plano, indent=2, ensure_ascii=False), encoding="utf-8")
    r, dt = rodar([PY, AQUI / "video_editar.py", v / "plano.json"])
    print("    " + "\n    ".join(r.stdout.strip().splitlines()[-4:]))
    final = v / "editado" / "v1-reels.mp4"
    checa(r.returncode == 0 and final.exists(), "video_editar.py (%.1f s)" % dt)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        return
    fp = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
    pr = json.loads(subprocess.run([fp, "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(final)],
                                   capture_output=True, text=True).stdout)
    vs = next(s for s in pr["streams"] if s["codec_type"] == "video")
    checa((vs["width"], vs["height"]) == (1080, 1920), "vídeo final em 1080 x 1920")
    checa(abs(float(pr["format"]["duration"]) - 6.0) < 0.3, "duração ~6 s (%.2f)" % float(pr["format"]["duration"]))
    m = subprocess.run([ff, "-v", "info", "-i", str(final), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", m.stderr)
    if lufs:
        checa(abs(float(lufs[-1]) + 14) <= 1.5, "volume perto de −14 LUFS (%s)" % lufs[-1])
    conf = sorted((v / "editado" / "v1-reels_conferencia").glob("*.jpg"))
    checa(len(conf) >= 3, "quadros de conferência (%d)" % len(conf))
    lidos = []
    for c in conf:
        t = K.ler_texto(Image.open(c).convert("RGB"))
        if t is None:
            break
        lidos += [x["texto"] for x in t]
    if conf and lidos is not None:
        dig = re.sub(r"\D", "", " ".join(lidos))
        checa("48215" not in dig and "305718" not in dig, "número da tela ilegível no vídeo final")
    checa((v / "editado" / "v1-reels_capa.jpg").exists(), "capa extraída")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pasta = Path(sys.argv[1]).resolve()
    if AQUI.parent in pasta.parents or pasta == AQUI.parent:
        sys.exit("Use uma pasta de saída fora da skill.")
    pasta.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    teste_cobrir(pasta)
    teste_foto(pasta)
    if "--sem-video" not in sys.argv:
        teste_video(pasta)
    print("\n%s em %.0f s. Saída em %s" % ("TUDO OK" if not FALHAS else "%d FALHA(S)" % len(FALHAS), time.time() - t0, pasta))
    sys.exit(1 if FALHAS else 0)


if __name__ == "__main__":
    main()
