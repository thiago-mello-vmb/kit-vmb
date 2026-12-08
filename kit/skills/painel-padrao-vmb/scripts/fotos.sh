#!/bin/zsh
# Fotos de página inteira de um painel (Regra 21): computador (1440px) e celular (390px), claro e escuro.
# Uso: fotos.sh "<caminho do painel .html>" "<pasta de saída>"
# O que já se aprendeu:
#  - sem --force-prefers-reduced-motion, os números saem no meio da contagem;
#  - o Chrome sem janela não abre com menos de ~500px; para 390px, o painel vai dentro de um iframe de 390px;
#  - o modo vem de --blink-settings=preferredColorScheme (1 = claro, 0 = escuro), com perfil próprio, sem tocar no Chrome da pessoa.
set -e
PAINEL="$1"; SAIDA="$2"
[[ -f "$PAINEL" && -n "$SAIDA" ]] || { echo "uso: fotos.sh <painel.html> <pasta de saída>"; exit 1; }
mkdir -p "$SAIDA"
CH="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
[[ -x "$CH" ]] || { echo "Não achei o Google Chrome. Instale ou defina CHROME=/caminho/do/chrome"; exit 1; }
if [[ -n "$PY" ]]; then :; elif [[ -x "$HOME/.venvs/kit-vmb/bin/python" ]]; then PY="$HOME/.venvs/kit-vmb/bin/python"; else PY=python3; fi
URL="file://$("$PY" -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1]))' "$PAINEL")"
PERFIL="$SAIDA/.chrome-perfil"; QUADRO="$SAIDA/.quadro-390.html"
print -r -- "<!doctype html><html><head><meta charset=\"utf-8\"><style>html,body{margin:0;background:#777}iframe{display:block;width:390px;height:7600px;border:0}</style></head><body><iframe src=\"$URL\"></iframe></body></html>" > "$QUADRO"
foto() { "$CH" --headless=new --use-mock-keychain --disable-gpu --hide-scrollbars --force-prefers-reduced-motion --allow-file-access-from-files \
  --user-data-dir="$PERFIL" --virtual-time-budget=9000 --force-device-scale-factor=$4 "--blink-settings=preferredColorScheme=$5" \
  --window-size=$2,$3 --screenshot="$SAIDA/$1.png" "$6" 2>/dev/null; }
foto desktop-claro 1440 1800 1 1 "$URL"
foto desktop-escuro 1440 1800 1 0 "$URL"
foto celular-claro 520 7600 2 1 "file://$QUADRO"
foto celular-escuro 520 7600 2 0 "file://$QUADRO"
# corta o celular em 390px, tira o fundo que sobra e divide em 3 partes (para ler e para o revisor)
"$PY" - "$SAIDA" <<'PYEOF'
import sys
from PIL import Image
d = sys.argv[1]
for nome in ["celular-claro", "celular-escuro"]:
    im = Image.open(f"{d}/{nome}.png").convert("RGB")
    im = im.crop((0, 0, 780, im.size[1])); px = im.load(); w, h = im.size; fim = h
    for y in range(h - 1, 0, -20):
        linha = [px[x, y] for x in range(0, w, 26)]
        if max(max(c) for c in linha) - min(min(c) for c in linha) > 30: fim = y + 40; break
    im = im.crop((0, 0, w, fim)); im.save(f"{d}/{nome}.png")
    alt = -(-fim // 3)
    for i in range(3): im.crop((0, i * alt, w, min(fim, (i + 1) * alt))).save(f"{d}/{nome}-{i + 1}.png")
PYEOF
rm -rf "$PERFIL" "$QUADRO"
ls "$SAIDA"
