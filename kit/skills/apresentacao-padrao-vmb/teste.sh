#!/bin/zsh
# Teste da skill: gera o deck de exemplo (HTML e PDF) e mede se algum slide estoura.
# Uso: zsh teste.sh <pasta de saída>
set -e
OUT="${1:?informe a pasta de saída}"; mkdir -p "$OUT"
D="${0:A:h}"
if [[ -n "${PY:-}" ]]; then :; elif [[ -x "$HOME/.venvs/kit-vmb/bin/python" ]]; then PY="$HOME/.venvs/kit-vmb/bin/python"; else PY=python3; fi
"$PY" "$D/exemplo/build_exemplo.py" "$OUT/exemplo.html" "$OUT/exemplo.pdf"
"$PY" "$D/motor/checa.py" "$OUT/exemplo.html"
ls -la "$OUT"
