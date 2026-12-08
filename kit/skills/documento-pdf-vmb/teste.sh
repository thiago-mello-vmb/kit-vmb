#!/bin/zsh
# Teste da skill: gera o documento de exemplo (HTML e PDF A4) e roda a conferência.
# Uso: zsh teste.sh <pasta de saída>
set -e
OUT="${1:?informe a pasta de saída}"; mkdir -p "$OUT"
D="${0:A:h}"
if [[ -n "${PY:-}" ]]; then :; elif [[ -x "$HOME/.venvs/kit-vmb/bin/python" ]]; then PY="$HOME/.venvs/kit-vmb/bin/python"; else PY=python3; fi
PYTHONDONTWRITEBYTECODE=1 "$PY" "$D/scripts/documento.py" "$D/exemplo/exemplo.md" "$OUT"
PYTHONDONTWRITEBYTECODE=1 "$PY" "$D/scripts/confere_pdf.py" "$OUT/exemplo.pdf"
