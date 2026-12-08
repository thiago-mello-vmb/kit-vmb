#!/usr/bin/env python3
"""Monta a versão editada a partir de um plano (JSON). O original nunca é alterado: cada entrega é um arquivo novo.

Uso:
    PY video_editar.py <plano.json>

Precisa do ffmpeg (Homebrew). O texto atrás da pessoa e o aviso de texto em cima do rosto usam o Apple Vision (Mac).

Plano (caminhos relativos à pasta do plano; tempos em segundos):
{
  "entrada": "bruto/IMG_1234.MOV",
  "saida": "editado/v1-reels.mp4",
  "formato": "9:16",                      # 9:16 (1080x1920) | 4:5 (1080x1350) | 1:1 | original
  "trechos": [                            # o que FICA, no tempo do original (zoom diferente = "corte com zoom")
    {"de": 0.8, "ate": 12.4},
    {"de": 13.1, "ate": 40.0, "x": 0.52, "y": 0.45, "zoom": 1.15}
  ],
  "enquadramento": {"x": 0.5, "y": 0.5, "zoom": 1.0},  # centro do recorte (0–1) e zoom; padrão de todos os trechos
  "luz": {"brilho": 0.0, "contraste": 1.0, "saturacao": 1.0, "gama": 1.0},
  "audio": {"lufs": -14, "passa_alta": 80, "tirar_chiado": false},
  "sons": true,                           # "pop" baixinho na entrada de cada gráfico
  "legenda": {"srt": "analise/legenda_aprovada.srt", "y": 0.70, "tam": 66, "caixa": false,
              "destaques": ["seguro de vida", "família"]},                      # tempos do ORIGINAL
  "textos": [{"texto": "Quanto vale a sua renda?", "de": 0, "ate": 3.0, "y": 0.18, "tam": 78, "caixa": true}],  # FINAL
  "graficos": [                           # tempos do FINAL; tipos e campos em video_graficos.py
    {"tipo": "numero", "valor": 1200000, "prefixo": "R$", "rotulo": "10 anos de custo de vida", "de": 5, "ate": 8, "y": 0.2},
    {"tipo": "icone", "nome": "escudo", "rotulo": "Proteção", "de": 9, "ate": 11, "y": 0.2},
    {"tipo": "lista", "itens": ["Filhos", "Renda concentrada"], "tempos": [12, 12.8], "ate": 15, "y": 0.22},
    {"tipo": "imagem", "arquivo": "fotos/foto.jpg", "de": 16, "ate": 19, "y": 0.3},
    {"tipo": "atras", "texto": "QUANTO?", "de": 0, "ate": 2.5, "y": 0.3, "tam": 260}
  ],
  "borrar": [{"x": 0.1, "y": 0.6, "w": 0.3, "h": 0.2, "de": 10, "ate": 14}],  # área do ORIGINAL (0–1), tempo do ORIGINAL
  "fps": 30,
  "capa": 1.5                             # opcional: tempo (no FINAL) do quadro para capa.jpg
}
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _kit as K  # noqa: E402
import video_graficos as G  # noqa: E402

BREW = "/opt/homebrew/bin"
FFMPEG = shutil.which("ffmpeg") or (BREW + "/ffmpeg")
FFPROBE = shutil.which("ffprobe") or (BREW + "/ffprobe")
FORMATOS = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080)}
if not Path(FFMPEG).exists():
    sys.exit("ffmpeg não encontrado. Instale com o Homebrew (brew install ffmpeg), com o OK de quem pediu.")
MAC = K.binario("visao")  # Apple Vision: rostos e recorte da pessoa (None fora do Mac)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(" ".join(cmd)[:3000])
        print(r.stderr[-4000:])
        sys.exit("ffmpeg falhou")
    return r


def probe(video):
    r = run([FFPROBE, "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(video)])
    d = json.loads(r.stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    w, h = v["width"], v["height"]
    if abs(rot) in (90, 270):
        w, h = h, w
    hdr = v.get("color_transfer") in ("arib-std-b67", "smpte2084")
    return {"w": w, "h": h, "hdr": hdr, "audio": a is not None, "dur": float(d["format"]["duration"])}


def ler_srt(path):
    blocos = []
    txt = Path(path).read_text(encoding="utf-8").replace("\r", "")
    for bloco in re.split(r"\n\s*\n", txt.strip()):
        linhas = bloco.strip().split("\n")
        if len(linhas) < 3:
            continue
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", linhas[1])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        de = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        ate = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        blocos.append({"de": de, "ate": ate, "texto": "\n".join(linhas[2:])})
    return blocos


def remapear(blocos, trechos):
    """Leva tempos do original para o final, cortando o que caiu fora."""
    out, off = [], 0.0
    for t in trechos:
        for b in blocos:
            de, ate = max(b["de"], t["de"]), min(b["ate"], t["ate"])
            if ate - de > 0.12:
                out.append(dict(b, de=off + de - t["de"], ate=off + ate - t["de"]))
        off += t["ate"] - t["de"]
    return sorted(out, key=lambda b: b["de"])


def recorte(t, padrao, SW, SH, W, H):
    """Retângulo do original que vira o quadro final deste trecho."""
    e = dict(padrao, **{k: t[k] for k in ("x", "y", "zoom") if k in t})
    alvo = W / H
    if SW / SH > alvo:
        cw, ch = SH * alvo, SH
    else:
        cw, ch = SW, SW / alvo
    cw, ch = cw / e["zoom"], ch / e["zoom"]
    cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2
    cx = int(min(max(e["x"] * SW - cw / 2, 0), SW - cw))
    cy = int(min(max(e["y"] * SH - ch / 2, 0), SH - ch))
    return cw, ch, cx, cy


def mascaras_pessoa(entrada, trechos, recs, W, H, de, ate, pasta, fps_m=15):
    """Máscara da pessoa (Vision) nos quadros já enquadrados, para o texto passar por trás."""
    q = Path(pasta)
    q.mkdir(parents=True, exist_ok=True)
    off = 0.0
    for i, t in enumerate(trechos):
        d = t["ate"] - t["de"]
        a, b = max(de, off), min(ate, off + d)
        if b > a:
            sub = q / ("t%02d" % i)
            sub.mkdir(exist_ok=True)
            cw, ch, cx, cy = recs[i]
            run([FFMPEG, "-v", "error", "-y", "-ss", "%.3f" % (t["de"] + a - off), "-t", "%.3f" % (b - a), "-i", str(entrada),
                 "-vf", "crop=%d:%d:%d:%d,scale=%d:%d,fps=%d" % (cw, ch, cx, cy, W // 2, H // 2, fps_m),
                 "-q:v", "3", str(sub / "m_%05d.jpg")])
            for j, f in enumerate(sorted(sub.glob("m_*.jpg"))):
                f.rename(q / ("p_%09d.jpg" % int(round((a + j / fps_m) * 1000))))
        off += d
    r = subprocess.run([str(MAC), "pessoa", str(q), str(q / "masc")], capture_output=True, text=True)
    lst = sorted((int(p.stem[2:]) / 1000, p) for p in (q / "masc").glob("p_*.png")) if r.returncode == 0 else []
    return lst


def main():
    plano_path = Path(sys.argv[1]).resolve()
    base = plano_path.parent
    P = json.loads(plano_path.read_text(encoding="utf-8"))
    entrada = (base / P["entrada"]).resolve()
    saida = (base / P["saida"]).resolve()
    saida.parent.mkdir(parents=True, exist_ok=True)
    info = probe(entrada)
    if info["hdr"]:
        # HDR do iPhone: usa a versão SDR feita pela Apple (avconvert), a mesma do analisar.py
        sdr = base / "analise" / "_sdr_apple.mov"
        if not sdr.exists() or sdr.stat().st_mtime < entrada.stat().st_mtime:
            sdr.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["avconvert", "-s", str(entrada), "-p", "PresetHighestQuality", "-o", str(sdr), "--replace"],
                           capture_output=True)
        if sdr.exists():
            print("HDR -> SDR pela Apple:", sdr.name)
            entrada = sdr
            info = probe(entrada)
    SW, SH = info["w"], info["h"]
    if P.get("formato", "9:16") == "original":
        W, H = SW - SW % 2, SH - SH % 2
    else:
        W, H = FORMATOS[P.get("formato", "9:16")]
    fps = P.get("fps", 30)
    padrao = dict({"x": 0.5, "y": 0.5, "zoom": 1.0}, **P.get("enquadramento", {}))
    trechos = P.get("trechos") or [{"de": 0, "ate": info["dur"]}]
    for t in trechos:
        t["ate"] = min(t["ate"], info["dur"])
    dur_final = sum(t["ate"] - t["de"] for t in trechos)
    recs = [recorte(t, padrao, SW, SH, W, H) for t in trechos]
    n = len(trechos)

    # ---------- vídeo ----------
    fv = []
    v = "[0:v]"
    for k, b in enumerate(P.get("borrar", [])):
        bx, by = int(b["x"] * SW) // 2 * 2, int(b["y"] * SH) // 2 * 2
        bw, bh = max(int(b["w"] * SW) // 2 * 2, 4), max(int(b["h"] * SH) // 2 * 2, 4)
        quando = ":enable='between(t,%s,%s)'" % (b.get("de", 0), b.get("ate", 1e6))
        fv.append("%ssplit[bA%d][bB%d]" % (v, k, k))
        # mosaico grosso + desfoque: letra e número ficam ilegíveis, não só borrados
        fv.append("[bB%d]crop=%d:%d:%d:%d,scale=%d:%d:flags=area,scale=%d:%d:flags=neighbor,boxblur=%d:2[bC%d]"
                  % (k, bw, bh, bx, by, max(bw // 40, 2), max(bh // 40, 2), bw, bh, max(2, min(bw, bh) // 30), k))
        fv.append("[bA%d][bC%d]overlay=%d:%d%s[bD%d]" % (k, k, bx, by, quando, k))
        v = "[bD%d]" % k
    fv.append("%ssplit=%d%s" % (v, n, "".join("[s%d]" % i for i in range(n))))
    for i, t in enumerate(trechos):
        cw, ch, cx, cy = recs[i]
        fv.append("[s%d]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos:out_range=tv,setsar=1,fps=%s[v%d]"
                  % (i, t["de"], t["ate"], cw, ch, cx, cy, W, H, fps, i))
    fv.append("%sconcat=n=%d:v=1:a=0[vc]" % ("".join("[v%d]" % i for i in range(n)), n))
    L = dict({"brilho": 0.0, "contraste": 1.0, "saturacao": 1.0, "gama": 1.0}, **P.get("luz", {}))
    fv.append("[vc]eq=brightness=%s:contrast=%s:saturation=%s:gamma=%s[ve]" % (L["brilho"], L["contraste"], L["saturacao"], L["gama"]))

    # ---------- camada gráfica ----------
    tmp = Path(tempfile.mkdtemp(prefix="editar_"))
    entradas = ["-i", str(entrada)]
    itens = []
    if P.get("legenda"):
        lg = P["legenda"]
        for b in remapear(ler_srt(base / lg["srt"]), trechos):
            itens.append(dict({"tipo": "legenda", "y": 0.70, "tam": 66, "caixa": False},
                              **{k: lg[k] for k in ("y", "tam", "caixa", "cor", "peso", "largura", "destaques", "cor_destaque") if k in lg}, **b))
    for tx in P.get("textos", []):
        itens.append(dict({"tipo": "texto", "y": 0.18, "tam": 78, "caixa": True}, **tx))
    for g in G.expandir(P.get("graficos", []), W, H):
        if g["tipo"] == "imagem":
            g["arquivo"] = str((base / g["arquivo"]).resolve())
        if g["tipo"] == "atras":
            if MAC:
                m = mascaras_pessoa(entrada, trechos, recs, W, H, g["de"], g["ate"], tmp / ("pessoa_%d" % len(itens)))
                if m:
                    g["_tempos_m"], g["_mascaras"] = [x[0] for x in m], [x[1] for x in m]
            if not g.get("_mascaras"):
                print("AVISO: sem máscara da pessoa; \"%s\" vai na frente" % g["texto"])
        itens.append(g)
    if itens:
        lista = G.camada(itens, W, H, dur_final, fps, tmp)
        entradas += ["-f", "concat", "-safe", "0", "-i", str(lista)]
        fv.append("[1:v]format=rgba[tx]")
        fv.append("[ve][tx]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[vo]")
    else:
        fv.append("[ve]format=yuv420p[vo]")

    # ---------- áudio ----------
    fa = []
    A = dict({"lufs": -14, "passa_alta": 80, "tirar_chiado": False}, **P.get("audio", {}))
    if info["audio"]:
        fa.append("[0:a]asplit=%d%s" % (n, "".join("[as%d]" % i for i in range(n))))
        for i, t in enumerate(trechos):
            d = t["ate"] - t["de"]
            fa.append("[as%d]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.03[a%d]"
                      % (i, t["de"], t["ate"], max(d - 0.03, 0), i))
        fa.append("%sconcat=n=%d:v=0:a=1[ac]" % ("".join("[a%d]" % i for i in range(n)), n))
        cadeia = "highpass=f=%s" % A["passa_alta"]
        if A["tirar_chiado"]:
            cadeia += ",afftdn=nf=-25"
        # 1ª passada: medir o volume do áudio já cortado (só o áudio)
        medir = fa + ["[ac]%s,loudnorm=I=%s:TP=-1.5:LRA=11:print_format=json[am]" % (cadeia, A["lufs"])]
        r = subprocess.run([FFMPEG, "-v", "info", "-y", "-i", str(entrada), "-filter_complex", ";".join(medir),
                            "-map", "[am]", "-f", "null", "-"], capture_output=True, text=True)
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
        if m:
            j = json.loads(m.group(0))
            cadeia += (",loudnorm=I=%s:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
                       % (A["lufs"], j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
        else:
            print("AVISO: não consegui medir o volume; loudnorm em uma passada")
            cadeia += ",loudnorm=I=%s:TP=-1.5:LRA=11" % A["lufs"]
        pops = sorted(g["de"] for g in itens if g["tipo"] != "legenda" and g.get("som", True) and g["de"] < dur_final)
        if P.get("sons") and pops:
            fa.append("[ac]%s,aresample=48000,aformat=channel_layouts=stereo[voz]" % cadeia)
            for k, tp in enumerate(pops):
                ms = int(tp * 1000)
                fa.append("aevalsrc=exprs='0.16*sin(2*PI*t*(1500-3800*t))*exp(-32*t)':s=48000:d=0.16,"
                          "aformat=channel_layouts=stereo,adelay=%d|%d[sx%d]" % (ms, ms, k))
            fa.append("[voz]%samix=inputs=%d:normalize=0:duration=first,alimiter=limit=0.89:level=false[ao]"
                      % ("".join("[sx%d]" % k for k in range(len(pops))), len(pops) + 1))
        else:
            fa.append("[ac]%s,aresample=48000[ao]" % cadeia)

    cmd = [FFMPEG, "-v", "error", "-stats", "-y"] + entradas + ["-filter_complex", ";".join(fv + fa), "-map", "[vo]"]
    if info["audio"]:
        cmd += ["-map", "[ao]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-r", str(fps), "-movflags", "+faststart", "-t", "%.3f" % dur_final, str(saida)]
    run(cmd)
    print("Pronto: %s (%.1f s, %dx%d)" % (saida, dur_final, W, H))

    # quadros de conferência: início, meio de cada legenda/texto/gráfico e fim
    conf = saida.parent / (saida.stem + "_conferencia")
    conf.mkdir(exist_ok=True)
    for f in conf.glob("*.jpg"):
        f.unlink()
    pontos = sorted({0.3, dur_final / 2, max(dur_final - 0.5, 0)} | {round((i["de"] + i["ate"]) / 2, 2) for i in itens})
    for t in pontos:
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", "%.2f" % t, "-i", str(saida), "-frames:v", "1",
                        "-vf", "scale=540:-2", "-q:v", "3", str(conf / ("c_%06.2fs.jpg" % t))])
    # texto ou gráfico em cima do rosto? (Vision do Mac nos quadros de conferência)
    if itens and MAC:
        rj = tmp / "rostos_conf.json"
        subprocess.run([str(MAC), "rostos", str(conf), str(rj)], capture_output=True)
        avisos = []
        if rj.exists():
            for q in json.loads(rj.read_text()):
                m = re.search(r"c_([\d.]+)s", q["quadro"])
                t = float(m.group(1)) if m else -1
                for it in itens:
                    if it["tipo"] == "atras" or "_caixa" not in it or not (it["de"] <= t <= it["ate"]):
                        continue
                    x0, y0, x1, y1 = it["_caixa"]
                    # só o rosto maior (o de quem fala); rosto pequeno costuma estar dentro de uma foto em cartão
                    for r in sorted(q["rostos"], key=lambda r: -r["w"] * r["h"])[:1]:
                        ix = max(0, min(x1, r["x"] + r["w"]) - max(x0, r["x"]))
                        iy = max(0, min(y1, r["y"] + r["h"]) - max(y0, r["y"]))
                        # avisa se cobre 10% do rosto OU se um quarto do texto está em cima do rosto
                        # (um título pequeno nos olhos cobre pouco do rosto, mas estraga o quadro)
                        area_txt = max((x1 - x0) * (y1 - y0), 1e-6)
                        if ix * iy > 0.10 * r["w"] * r["h"] or ix * iy > 0.25 * area_txt:
                            nome = it.get("texto") or it.get("rotulo") or it.get("nome") or it["tipo"]
                            avisos.append("%.2fs: %s \"%s\" cobre o rosto" % (t, it["tipo"], str(nome).replace("\n", " ")[:40]))
        for a in sorted(set(avisos)):
            print("AVISO:", a)
        if not avisos:
            print("Nada em cima do rosto nos quadros de conferência.")
    if P.get("capa") is not None:
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", str(P["capa"]), "-i", str(saida), "-frames:v", "1", "-q:v", "2",
                        str(saida.parent / (saida.stem + "_capa.jpg"))])
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
