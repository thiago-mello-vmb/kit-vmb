#!/bin/zsh
# Teste da skill: cobre dados numa tela falsa e confere por OCR, recorta uma foto falsa nos formatos
# e, se houver ffmpeg, edita um vídeo de 6 s. Tudo com imagens e vídeo gerados na hora.
# Uso: zsh teste.sh <pasta de saída>
set -e
OUT="${1:?informe a pasta de saída}"; mkdir -p "$OUT"
D="${0:A:h}"
if [[ -n "${PY:-}" ]]; then :; elif [[ -x "$HOME/.venvs/kit-vmb/bin/python" ]]; then PY="$HOME/.venvs/kit-vmb/bin/python"; else PY=python3; fi
PYTHONDONTWRITEBYTECODE=1 "$PY" "$D/scripts/teste.py" "$OUT"
