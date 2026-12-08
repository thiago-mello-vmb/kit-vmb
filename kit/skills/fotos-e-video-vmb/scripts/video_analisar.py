#!/usr/bin/env python3
"""Lê um vídeo e deixa pronto o material para o diagnóstico. O vídeo original não é alterado.

Uso:
    PY video_analisar.py <video> [--saida PASTA] [--passo 1.0]

Precisa do ffmpeg (Homebrew). O rosto em cada quadro usa o Apple Vision (Mac); a transcrição usa o
reconhecedor de fala do macOS 26. Sem eles, o resto sai igual e o relatório avisa o que faltou.

Gera na pasta de saída (padrão: <pasta do vídeo>/../analise se o vídeo estiver em bruto/, senão <pasta>/analise):
    ficha.json            dados técnicos (ffprobe)
    quadros/              um quadro a cada --passo segundos (em pé, já girado)
    folha_01.jpg ...      folhas de contato com o tempo de cada quadro
    cortes.json           mudanças de cena
    rostos.json           rosto em cada quadro (Vision, do Mac)
    nitidez.json          nitidez do rosto em cada quadro (variância do Laplaciano), para a capa
    audio.wav             áudio 16 kHz mono para transcrever
    transcricao.json/.txt fala com tempo (Apple, no Mac, pt-BR)
    legenda_rascunho.srt  legenda em blocos curtos (conferir antes de queimar)
    relatorio.md          resumo com os números para o diagnóstico
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import _kit as K  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

BREW = "/opt/homebrew/bin"
FFMPEG = shutil.which("ffmpeg") or (BREW + "/ffmpeg")
FFPROBE = shutil.which("ffprobe") or (BREW + "/ffprobe")
GLOSSARIO = AQUI / "glossario.json"
if not os.path.exists(FFMPEG):
    sys.exit("ffmpeg não encontrado. Instale com o Homebrew (brew install ffmpeg), com o OK de quem pediu.")
# Palavras de apoio para conferir (nem toda ocorrência é muleta; o reconhecedor costuma omitir "é…" e "hã").
VICIOS = ["né", "tipo", "então", "aí", "assim", "beleza", "ok", "enfim"]


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def fmt(t):
    m, s = divmod(max(t, 0), 60)
    return "%02d:%04.1f" % (m, s)


def fmt_srt(t):
    ms = int(round(max(t, 0) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def ficha(video):
    r = run([FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)])
    if r.returncode != 0:
        sys.exit("ffprobe falhou: " + r.stderr)
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    rot = 0
    for sd in (v or {}).get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    if v and "tags" in v and "rotate" in v["tags"]:
        rot = int(v["tags"]["rotate"])
    w, h = (v["width"], v["height"]) if v else (0, 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    num, den = (v.get("avg_frame_rate", "0/1").split("/") if v else ("0", "1"))
    fps = float(num) / float(den) if float(den) else 0
    trc = (v or {}).get("color_transfer", "")
    resumo = {
        "arquivo": Path(video).name,
        "duracao_s": round(float(d["format"].get("duration", 0)), 2),
        "tamanho_mb": round(int(d["format"].get("size", 0)) / 1e6, 1),
        "largura": w, "altura": h, "rotacao": rot,
        "orientacao": "vertical" if h > w else ("quadrado" if h == w else "horizontal"),
        "proporcao": "%.3f" % (w / h if h else 0),
        "fps": round(fps, 2),
        "codec_video": (v or {}).get("codec_name"),
        "bits": (v or {}).get("bits_per_raw_sample") or (v or {}).get("pix_fmt"),
        "hdr": trc in ("arib-std-b67", "smpte2084"),
        "transferencia_cor": trc,
        "codec_audio": (a or {}).get("codec_name"),
        "audio_hz": (a or {}).get("sample_rate"),
        "audio_canais": (a or {}).get("channels"),
        "criado_em": d["format"].get("tags", {}).get("creation_time"),
        "aparelho": d["format"].get("tags", {}).get("com.apple.quicktime.model"),
    }
    return resumo, d


def versao_sdr(video, pasta):
    """iPhone grava em HDR (HLG/Dolby Vision). O ffmpeg do Homebrew não converte HDR,
    então uso a conversão da própria Apple (avconvert), a mesma do app Fotos.
    Fica em analise/_sdr_apple.mov e o video_editar.py reaproveita."""
    sdr = pasta / "_sdr_apple.mov"
    if not sdr.exists() or sdr.stat().st_mtime < Path(video).stat().st_mtime:
        r = run(["avconvert", "-s", str(video), "-p", "PresetHighestQuality", "-o", str(sdr), "--replace"])
        if r.returncode != 0 or not sdr.exists():
            print("Aviso: conversão HDR→SDR falhou; sigo com o original.", r.stderr[-300:])
            return Path(video)
    return sdr


def extrair_quadros(video, pasta, passo):
    pasta.mkdir(parents=True, exist_ok=True)
    for f in pasta.glob("q_*.jpg"):
        f.unlink()
    vf = "fps=1/%g" % passo
    vf += ",scale='if(gt(iw,ih),960,-2)':'if(gt(iw,ih),-2,960)'"
    run([FFMPEG, "-v", "error", "-i", str(video), "-vf", vf, "-q:v", "3", str(pasta / "q_%05d.jpg")])
    arquivos = sorted(pasta.glob("q_*.jpg"))
    tempos = []
    for i, f in enumerate(arquivos):
        t = i * passo
        novo = pasta / ("q_%06.1fs.jpg" % t)
        f.rename(novo)
        tempos.append((t, novo))
    return tempos


def fonte(tam, peso="Bold"):
    for caminho in ["/System/Library/Fonts/Avenir Next.ttc", "/System/Library/Fonts/HelveticaNeue.ttc"]:
        if os.path.exists(caminho):
            for i in range(12):
                try:
                    f = ImageFont.truetype(caminho, tam, index=i)
                except Exception:
                    break
                if f.getname()[1] == peso:
                    return f
            return ImageFont.truetype(caminho, tam)
    return ImageFont.load_default()


def folhas(tempos, saida, por_folha=30, colunas=6):
    paths = []
    if not tempos:
        return paths
    thumb_w = 240
    f = fonte(22)
    for n in range(0, len(tempos), por_folha):
        lote = tempos[n:n + por_folha]
        im0 = Image.open(lote[0][1])
        th = int(im0.height * thumb_w / im0.width)
        linhas = (len(lote) + colunas - 1) // colunas
        folha = Image.new("RGB", (colunas * (thumb_w + 8) + 8, linhas * (th + 36) + 8), (24, 24, 24))
        d = ImageDraw.Draw(folha)
        for i, (t, p) in enumerate(lote):
            im = Image.open(p).convert("RGB").resize((thumb_w, th))
            x = 8 + (i % colunas) * (thumb_w + 8)
            y = 8 + (i // colunas) * (th + 36)
            folha.paste(im, (x, y))
            d.text((x + 4, y + th + 4), fmt(t), fill=(255, 220, 80), font=f)
        p = saida / ("folha_%02d.jpg" % (n // por_folha + 1))
        folha.save(p, quality=85)
        paths.append(p)
    return paths


def cortes_de_cena(video, limiar=0.30):
    r = run([FFMPEG, "-v", "info", "-i", str(video), "-an", "-vf",
             "scale=320:-2,select='gt(scene,%s)',showinfo" % limiar, "-f", "null", "-"])
    return [round(float(m), 2) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def luz(tempos):
    out = []
    for t, p in tempos:
        a = np.asarray(Image.open(p).convert("L"), dtype=np.float32)
        out.append({"t": t, "media": round(float(a.mean()), 1),
                    "estourado_pct": round(float((a >= 250).mean() * 100), 2),
                    "escuro_pct": round(float((a <= 12).mean() * 100), 2)})
    return out


def audio(video, saida):
    wav = saida / "audio.wav"
    r = run([FFMPEG, "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)])
    if r.returncode != 0:
        return None, {}
    m = {}
    r = run([FFMPEG, "-v", "info", "-i", str(video), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    for chave, rx in [("lufs", r"I:\s+(-?[\d.]+) LUFS"), ("lra", r"LRA:\s+(-?[\d.]+) LU"), ("pico_dbtp", r"Peak:\s+(-?[\d.]+) dBFS")]:
        mm = re.search(rx, tail)
        if mm:
            m[chave] = float(mm.group(1))
    r = run([FFMPEG, "-v", "info", "-i", str(video), "-vn", "-af", "silencedetect=noise=-35dB:d=0.45", "-f", "null", "-"])
    ini = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    fim = re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", r.stderr)
    sil = []
    for i, s in enumerate(ini):
        if i < len(fim):
            sil.append({"de": round(max(s, 0), 2), "ate": round(float(fim[i][0]), 2), "dur": round(float(fim[i][1]), 2)})
        else:
            sil.append({"de": round(max(s, 0), 2), "ate": None, "dur": None})
    m["silencios"] = sil
    # ruído de fundo: volume nos silêncios
    return wav, m


def transcrever(wav, saida):
    exe = K.binario("fala")
    if not exe:
        print("Aviso: transcrição indisponível (precisa do macOS 26). A legenda vai ter que ser escrita à mão (SRT).")
        return None
    j = saida / "transcricao.json"
    r = run([str(exe), str(wav), str(j), str(GLOSSARIO)])
    if r.returncode != 0 or not j.exists():
        print("Transcrição falhou:", r.stdout, r.stderr[-500:])
        return None
    t = json.loads(j.read_text())
    trocas = json.loads(GLOSSARIO.read_text(encoding="utf-8")).get("trocas", {}) if GLOSSARIO.exists() else {}
    feitas = []

    def corrigir(txt):
        for errado, certo in trocas.items():
            novo = re.sub(r"(?<!\w)%s(?!\w)" % re.escape(errado), certo, txt, flags=re.I)
            if novo != txt:
                feitas.append("%s→%s" % (errado, certo))
                txt = novo
        return txt

    for s in t["segmentos"]:
        s["texto"] = corrigir(s["texto"])
        for w in s["palavras"]:
            w["w"] = corrigir(w["w"])
    t["trocas_do_glossario"] = sorted(set(feitas))
    j.write_text(json.dumps(t, indent=2, ensure_ascii=False))
    return t


def encaixar_nos_silencios(blocos, silencios):
    """O reconhecedor da Apple espalha a pausa pelas palavras vizinhas (erro de até ~1 s).
    Uma legenda não começa nem termina dentro de um silêncio medido."""
    for b in blocos:
        for s in silencios:
            if s["ate"] is None:
                continue
            if s["de"] - 0.05 <= b["de"] < s["ate"]:
                b["de"] = s["ate"]
            if s["de"] < b["ate"] <= s["ate"] + 0.05:
                b["ate"] = max(s["de"] + 0.15, b["de"] + 0.3)
    return [b for b in blocos if b["ate"] - b["de"] >= 0.25]


def blocos_legenda(trans, max_chars=26, max_palavras=5, max_dur=2.2):
    palavras = []
    for s in trans["segmentos"]:
        for w in s["palavras"]:
            txt = w["w"].strip()
            if txt and "s" in w:
                palavras.append((w["s"], w["e"], txt))
    blocos, atual = [], []
    for p in palavras:
        texto = " ".join(x[2] for x in atual + [p])
        dur = p[1] - atual[0][0] if atual else 0
        # se a próxima palavra fecha a frase ou a oração, aceita até 8 letras a mais para não partir no meio
        fecha = re.search(r"[,;:.!?]$", p[2]) and len(texto) <= max_chars + 8 and len(atual) <= max_palavras
        quebra = atual and ((len(texto) > max_chars and not fecha) or (len(atual) >= max_palavras and not fecha) or dur > max_dur + (0.8 if fecha else 0)
                            or re.search(r"[.!?]$", atual[-1][2])
                            or (re.search(r"[,;:]$", atual[-1][2]) and len(atual) >= 2)
                            or (p[0] - atual[-1][1]) > 0.35)
        if quebra:
            blocos.append(atual)
            atual = []
        atual.append(p)
    if atual:
        blocos.append(atual)
    # palavra sozinha numa legenda ("bem?") volta para o bloco anterior, se couber
    i = 1
    while i < len(blocos):
        b, ant = blocos[i], blocos[i - 1]
        junto = " ".join(x[2] for x in ant + b)
        if len(b) == 1 and len(junto) <= max_chars + 8 and not re.search(r"[.!?]$", ant[-1][2]):
            blocos[i - 1] = ant + b
            del blocos[i]
        else:
            i += 1
    out = []
    for b in blocos:
        out.append({"de": b[0][0], "ate": b[-1][1], "texto": " ".join(x[2] for x in b)})
    for i in range(len(out) - 1):  # emenda pequenos buracos para a legenda não piscar
        if out[i + 1]["de"] - out[i]["ate"] < 0.25:
            out[i]["ate"] = out[i + 1]["de"]
    return out


def escrever_srt(blocos, path):
    linhas = []
    for i, b in enumerate(blocos, 1):
        linhas += [str(i), "%s --> %s" % (fmt_srt(b["de"]), fmt_srt(b["ate"])), b["texto"], ""]
    path.write_text("\n".join(linhas), encoding="utf-8")


def rostos(pasta_quadros, saida):
    exe = K.binario("visao")
    if not exe:
        print("Aviso: detector de rostos indisponível (precisa do Mac).")
        return []
    j = saida / "rostos.json"
    r = run([str(exe), "rostos", str(pasta_quadros), str(j)])
    if r.returncode != 0:
        print("Rostos falhou:", r.stdout, r.stderr[-500:])
        return []
    return json.loads(j.read_text())


def nitidez(rs, pasta_quadros):
    """Nitidez (variância do Laplaciano) na região do rosto maior; sem rosto, no quadro inteiro.
    Serve para escolher a capa e achar trecho tremido ou fora de foco. Só vale comparar dentro do mesmo vídeo."""
    out = []
    for q in rs:
        p = pasta_quadros / q["quadro"]
        if not p.exists():
            continue
        a = np.asarray(Image.open(p).convert("L"), dtype=np.float32)
        H, W = a.shape
        r = max(q["rostos"], key=lambda r: r["w"] * r["h"]) if q["rostos"] else None
        if r:
            x0, y0 = int(max(r["x"], 0) * W), int(max(r["y"], 0) * H)
            x1, y1 = int(min(r["x"] + r["w"], 1) * W), int(min(r["y"] + r["h"], 1) * H)
            if x1 - x0 >= 16 and y1 - y0 >= 16:
                a = a[y0:y1, x0:x1]
        lap = -4 * a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
        out.append({"t": tempo_do_quadro(q["quadro"]), "quadro": q["quadro"], "nitidez": round(float(lap.var()), 1),
                    "rosto": bool(r), "qualidade": r.get("qualidade") if r else None})
    return out


def sugerir_capa(nit, dur, n=3, folga=2.0):
    """Quadros com rosto, longe do começo e do fim, ordenados por nitidez e pela qualidade de captura do Vision."""
    cands = [x for x in nit if x["rosto"] and 1.0 <= x["t"] <= dur - 1.0]
    if not cands:
        return []
    top = max(x["nitidez"] for x in cands) or 1.0
    for x in cands:
        nn = x["nitidez"] / top
        x["nota"] = round(0.6 * nn + 0.4 * (x["qualidade"] if x["qualidade"] is not None else nn), 3)
    escolha = []
    for x in sorted(cands, key=lambda x: -x["nota"]):
        if all(abs(x["t"] - e["t"]) >= folga for e in escolha):
            escolha.append(x)
        if len(escolha) == n:
            break
    return escolha


def tempo_do_quadro(nome):
    m = re.search(r"q_([\d.]+)s", nome)
    return float(m.group(1)) if m else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--saida")
    ap.add_argument("--passo", type=float, default=None)
    a = ap.parse_args()
    video = Path(a.video).resolve()
    if a.saida:
        saida = Path(a.saida)
    elif video.parent.name == "bruto":
        saida = video.parent.parent / "analise"
    else:
        saida = video.parent / "analise"
    saida.mkdir(parents=True, exist_ok=True)

    info, bruto = ficha(video)
    (saida / "ficha.json").write_text(json.dumps({"resumo": info, "ffprobe": bruto}, indent=2, ensure_ascii=False))
    dur = info["duracao_s"]
    passo = a.passo or (0.5 if dur <= 45 else 1.0 if dur <= 120 else 2.0)
    print("Ficha:", info)

    imagem = versao_sdr(video, saida) if info["hdr"] else video
    tempos = extrair_quadros(imagem, saida / "quadros", passo)
    fl = folhas(tempos, saida)
    cortes = cortes_de_cena(imagem)
    (saida / "cortes.json").write_text(json.dumps(cortes))
    lz = luz(tempos)
    (saida / "luz.json").write_text(json.dumps(lz, indent=1))
    rs = rostos(saida / "quadros", saida)
    nit = nitidez(rs, saida / "quadros")
    (saida / "nitidez.json").write_text(json.dumps(nit, indent=1))

    wav, med = (None, {})
    trans, blocos = None, []
    if info["codec_audio"]:
        wav, med = audio(video, saida)
        (saida / "audio.json").write_text(json.dumps(med, indent=1, ensure_ascii=False))
        if wav:
            trans = transcrever(wav, saida)
    if trans:
        linhas = ["[%s–%s] %s" % (fmt(s["s"]), fmt(s["e"]), s["texto"].strip()) for s in trans["segmentos"]]
        (saida / "transcricao.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
        blocos = encaixar_nos_silencios(blocos_legenda(trans), med.get("silencios", []))
        escrever_srt(blocos, saida / "legenda_rascunho.srt")

    # ---- relatório ----
    R = ["# Análise de %s" % info["arquivo"], ""]
    R += ["## Ficha", "",
          "- Duração: %s (%.1f s) · %s × %s · %s · %s fps · %s MB" % (fmt(dur), dur, info["largura"], info["altura"], info["orientacao"], info["fps"], info["tamanho_mb"]),
          "- Vídeo: %s, %s%s · Áudio: %s, %s Hz, %s canal(is)" % (info["codec_video"], info["bits"], " · **HDR** (%s)" % info["transferencia_cor"] if info["hdr"] else "", info["codec_audio"], info["audio_hz"], info["audio_canais"]),
          "- Aparelho: %s · Gravado em: %s" % (info["aparelho"], info["criado_em"]),
          "- Quadros: %d (um a cada %g s) · Folhas: %s" % (len(tempos), passo, ", ".join(p.name for p in fl)), ""]

    com_rosto = [q for q in rs if q["rostos"]]
    R += ["## Rosto", ""]
    if rs:
        R.append("- Rosto visível em %d de %d quadros (%.0f%%)." % (len(com_rosto), len(rs), 100 * len(com_rosto) / max(len(rs), 1)))
        if com_rosto:
            maiores = [max(q["rostos"], key=lambda r: r["w"] * r["h"]) for q in com_rosto]
            cx = np.median([r["x"] + r["w"] / 2 for r in maiores])
            cy = np.median([r["y"] + r["h"] / 2 for r in maiores])
            alt = np.median([r["h"] for r in maiores])
            R.append("- Centro do rosto (mediana): x=%.2f, y=%.2f da tela · altura do rosto = %.0f%% da altura do quadro." % (cx, cy, alt * 100))
            R.append("- Variação do centro x: %.2f a %.2f (se for grande, a pessoa se mexe muito ou há mais de uma tomada)." % (
                min(r["x"] + r["w"] / 2 for r in maiores), max(r["x"] + r["w"] / 2 for r in maiores)))
            varios = [tempo_do_quadro(q["quadro"]) for q in rs if len(q["rostos"]) > 1]
            if varios:
                R.append("- Mais de um rosto em %d quadros (primeiro em %s): conferir se é gente que não pode aparecer." % (len(varios), fmt(varios[0])))
        sem = [tempo_do_quadro(q["quadro"]) for q in rs if not q["rostos"]]
        if sem:
            R.append("- Sem rosto em: %s" % ", ".join(fmt(t) for t in sem[:25]) + (" …" if len(sem) > 25 else ""))
    R.append("")

    R += ["## Nitidez e capa", ""]
    com = [x for x in nit if x["rosto"]]
    if com:
        med_n = float(np.median([x["nitidez"] for x in com]))
        mole = [x["t"] for x in com if x["nitidez"] < 0.4 * med_n]
        if mole:
            R.append("- Rosto tremido ou fora de foco (menos de 40%% da nitidez mediana) em %d quadros: %s" % (
                len(mole), ", ".join(fmt(t) for t in mole[:15]) + (" …" if len(mole) > 15 else "")))
        else:
            R.append("- Nitidez do rosto estável: nenhum quadro muito abaixo da mediana.")
        capa = sugerir_capa(nit, dur)
        if capa:
            R.append("- Capa sugerida (rosto mais nítido, fora do 1º e do último segundo): " + ", ".join(
                "%s (%s)" % (fmt(x["t"]), x["quadro"]) for x in capa) + ". Olhar os quadros antes de escolher: boca e olhos.")
    else:
        R.append("- Sem rosto nos quadros: a capa precisa ser escolhida a olho.")
    R.append("")

    R += ["## Luz", ""]
    if lz:
        medias = [x["media"] for x in lz]
        R.append("- Brilho médio (0–255): %.0f (mín. %.0f, máx. %.0f). Bom para rosto: ~90–150." % (np.mean(medias), min(medias), max(medias)))
        est = [x for x in lz if x["estourado_pct"] > 3]
        esc = [x for x in lz if x["escuro_pct"] > 15]
        if est:
            R.append("- Estourado (>3%% branco puro) em %d quadros, ex.: %s" % (len(est), ", ".join(fmt(x["t"]) for x in est[:8])))
        if esc:
            R.append("- Muito escuro (>15%% preto) em %d quadros, ex.: %s" % (len(esc), ", ".join(fmt(x["t"]) for x in esc[:8])))
    R.append("")

    R += ["## Cortes de cena", "", "- %s" % (", ".join(fmt(c) for c in cortes) if cortes else "Nenhum: tomada única."), ""]

    R += ["## Áudio", ""]
    if med:
        R.append("- Volume integrado: %s LUFS (alvo para Reels: −14) · Pico: %s dBFS · Variação (LRA): %s LU" % (med.get("lufs"), med.get("pico_dbtp"), med.get("lra")))
        sil = med.get("silencios", [])
        R.append("- Silêncios (≥0,45 s, abaixo de −35 dB): %d" % len(sil))
        for s in sil[:40]:
            R.append("  - %s → %s (%s s)" % (fmt(s["de"]), fmt(s["ate"]) if s["ate"] is not None else "fim", s["dur"]))
    else:
        R.append("- Sem trilha de áudio.")
    R.append("")

    if trans:
        texto = " ".join(s["texto"] for s in trans["segmentos"])
        n_pal = len(texto.split())
        fala_ini = min((s["s"] for s in trans["segmentos"]), default=0)
        fala_fim = max((s["e"] for s in trans["segmentos"]), default=0)
        R += ["## Fala", "",
              "- Primeira palavra em %s · última em %s · %d palavras · %.0f palavras/min (natural: 140–170)." % (fmt(fala_ini), fmt(fala_fim), n_pal, n_pal / max((fala_fim - fala_ini) / 60, 1e-6)),
              "- Gancho (o que se ouve nos 3 primeiros segundos de fala):"]
        gancho = [w["w"] for s in trans["segmentos"] for w in s["palavras"] if "s" in w and w["s"] < fala_ini + 3]
        R.append("  > %s" % "".join(gancho).strip())
        baixa = [w["w"].strip() for s in trans["segmentos"] for w in s["palavras"] if w.get("c", 1) < 0.5]
        if baixa:
            R.append("- Palavras com baixa confiança (conferir na legenda): %s" % ", ".join(baixa[:30]))
        low = texto.lower()
        vic = {v: len(re.findall(r"\b%s\b" % re.escape(v.strip(".")), low)) for v in VICIOS}
        vic = {k: v for k, v in vic.items() if v}
        if vic:
            R.append("- Palavras de apoio (conferir se são muleta): %s" % ", ".join("%s ×%d" % kv for kv in vic.items()))
        if trans.get("trocas_do_glossario"):
            R.append("- Corrigido pelo glossário: %s" % ", ".join(trans["trocas_do_glossario"]))
        R += ["- Legenda em rascunho: %d blocos em legenda_rascunho.srt." % len(blocos), "",
              "## Transcrição", "", "```", (saida / "transcricao.txt").read_text().strip(), "```", ""]

    (saida / "relatorio.md").write_text("\n".join(R), encoding="utf-8")
    print("Pronto:", saida / "relatorio.md")


if __name__ == "__main__":
    main()
