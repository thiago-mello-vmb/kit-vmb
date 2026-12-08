#!/bin/zsh
# Teste da skill: tira as fotos do painel de exemplo (computador e celular, claro e escuro).
# Uso: zsh teste.sh <pasta de saída>
set -e
OUT="${1:?informe a pasta de saída}"; mkdir -p "$OUT"
D="${0:A:h}"
zsh "$D/scripts/fotos.sh" "$D/modelo/painel-exemplo.html" "$OUT"
