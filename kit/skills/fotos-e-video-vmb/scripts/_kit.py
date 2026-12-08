"""Peças comuns dos scripts de fotos e vídeo do Kit VMB.

- abrir(): abre a foto já endireitada pelo EXIF e em sRGB.
- salvar_jpeg() / salvar_png(): grava sem EXIF (some a localização GPS e o modelo do aparelho).
- tem_metadados(): confere se sobrou EXIF ou GPS num arquivo.
- binario(): compila, na primeira vez, as ferramentas do macOS (visao.swift, fala.swift) e devolve o caminho.
- ler_texto(), ler_rostos(), mascara_pessoa(): usam o Apple Vision. Fora do Mac devolvem None.

O binário compilado fica em ~/.cache/kit-vmb/bin (ou na pasta da variável KIT_VMB_CACHE).
"""
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageCms, ImageOps

AQUI = Path(__file__).resolve().parent
CACHE = Path(os.environ.get("KIT_VMB_CACHE") or (Path.home() / ".cache" / "kit-vmb"))
SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()


def aviso(msg):
    print("AVISO: " + msg, file=sys.stderr)


# ---------------------------------------------------------------- arquivos

def abrir(caminho, srgb=True):
    """Foto endireitada pela orientação do EXIF e convertida para sRGB (RGB ou RGBA)."""
    im = Image.open(caminho)
    im = ImageOps.exif_transpose(im)
    icc = im.info.get("icc_profile")
    alfa = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    im = im.convert("RGBA" if alfa else "RGB")
    if srgb and icc:
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            if "srgb" not in (ImageCms.getProfileDescription(src) or "").lower():
                modo = im.mode
                im = ImageCms.profileToProfile(im, src, ImageCms.createProfile("sRGB"), outputMode=modo)
        except Exception as e:  # perfil estranho: segue sem converter
            aviso("perfil de cor não convertido (%s)" % e)
    return im


def salvar_jpeg(im, caminho, qualidade=92):
    """JPEG 4:4:4 em sRGB, sem EXIF (sem GPS e sem dados do aparelho)."""
    if im.mode != "RGB":
        fundo = Image.new("RGB", im.size, (255, 255, 255))
        fundo.paste(im, mask=im.getchannel("A") if "A" in im.getbands() else None)
        im = fundo
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    im.save(caminho, "JPEG", quality=qualidade, subsampling=0, optimize=True, icc_profile=SRGB)


def salvar_png(im, caminho):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    im.save(caminho, "PNG", optimize=True, icc_profile=SRGB)


def salvar(im, caminho, qualidade=92):
    """Grava pelo formato da extensão (.jpg/.jpeg ou .png), sempre sem EXIF."""
    ext = Path(caminho).suffix.lower()
    if ext in (".jpg", ".jpeg"):
        salvar_jpeg(im, caminho, qualidade)
    elif ext == ".png":
        salvar_png(im, caminho)
    else:
        sys.exit("Extensão de saída não suportada: %s (use .jpg ou .png)" % ext)


def tem_metadados(caminho):
    """Devolve a lista do que sobrou de metadado sensível ('EXIF', 'GPS'), ou lista vazia."""
    im = Image.open(caminho)
    sobra = []
    exif = im.getexif()
    if exif and len(exif):
        sobra.append("EXIF")
        try:
            if exif.get_ifd(0x8825):
                sobra.append("GPS")
        except Exception:
            pass
    if "exif" in im.info:
        sobra.append("EXIF bruto")
    return sorted(set(sobra))


def mesmo_arquivo(a, b):
    try:
        return Path(a).resolve() == Path(b).resolve()
    except Exception:
        return False


# ---------------------------------------------------------------- ferramentas do macOS

def binario(nome):
    """Compila <nome>.swift (na primeira vez ou quando o código muda) e devolve o caminho. None fora do Mac."""
    if platform.system() != "Darwin":
        return None
    src = AQUI / (nome + ".swift")
    dst = CACHE / "bin" / nome
    marca = CACHE / "bin" / (nome + ".sha256")
    h = hashlib.sha256(src.read_bytes()).hexdigest()
    if dst.exists() and marca.exists() and marca.read_text().strip() == h:
        return dst
    if not shutil.which("swiftc"):
        aviso("swiftc não encontrado. Instale as ferramentas de linha de comando da Apple (xcode-select --install).")
        return None
    dst.parent.mkdir(parents=True, exist_ok=True)
    print("Compilando %s.swift (só na primeira vez)..." % nome, file=sys.stderr)
    r = subprocess.run(["swiftc", "-O", str(src), "-o", str(dst)], capture_output=True, text=True)
    if r.returncode != 0:
        aviso("não consegui compilar %s.swift:\n%s" % (nome, r.stderr[-1500:]))
        return None
    marca.write_text(h)
    return dst


def _rodar_visao(cmd, im):
    exe = binario("visao")
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "img.png")
        im.convert("RGB").save(p)
        r = subprocess.run([str(exe), cmd, p], capture_output=True, text=True)
    linhas = [l for l in r.stdout.splitlines() if l.startswith("{")]
    if r.returncode != 0 or not linhas:
        aviso("Vision falhou (%s): %s" % (cmd, (r.stderr or r.stdout)[-400:]))
        return None
    d = json.loads(linhas[0])
    if "erro" in d:
        aviso("Vision não leu a imagem (%s)" % d["erro"])
        return None
    return d


def ler_texto(im):
    """Linhas de texto lidas na imagem: [{'texto', 'conf', 'caixa': [x0, y0, x1, y1]}] em pixels. None fora do Mac."""
    d = _rodar_visao("texto", im)
    return None if d is None else d.get("textos", [])


def ler_rostos(im):
    """Rostos com 'bbox' [x, y, largura, altura] em pixels e os marcos (olhos, boca...). None fora do Mac."""
    d = _rodar_visao("marcos", im)
    return None if d is None else d.get("rostos", [])


def mascara_pessoa(im):
    """Máscara das pessoas (0 a 1, mesmo tamanho da foto) como array numpy. None se não der."""
    import numpy as np
    exe = binario("visao")
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as t:
        p, m = os.path.join(t, "img.png"), os.path.join(t, "m.png")
        im.convert("RGB").save(p)
        r = subprocess.run([str(exe), "pessoa", p, m], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(m):
            return None
        return np.asarray(Image.open(m).convert("L").resize(im.size, Image.BILINEAR), dtype=np.float32) / 255
