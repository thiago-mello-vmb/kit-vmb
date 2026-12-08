#!/bin/zsh
# Teste da skill: roda o autoteste com dados inventados e gera um relatório de exemplo.
# Uso: zsh teste.sh <pasta de saída>
set -e
OUT="${1:?informe a pasta de saída}"; mkdir -p "$OUT"
D="${0:A:h}"
if [[ -n "${PY:-}" ]]; then :; elif [[ -x "$HOME/.venvs/kit-vmb/bin/python" ]]; then PY="$HOME/.venvs/kit-vmb/bin/python"; else PY=python3; fi
PYTHONDONTWRITEBYTECODE=1 "$PY" "$D/scripts/autoteste.py" "$OUT"
