#!/bin/bash
# Tira print de um relatório HTML local para conferir na tela (o painel do navegador não fotografa arquivo local).
# Usa o Chrome em modo invisível, com um perfil temporário, separado do perfil da pessoa.
# Uso: bash print_relatorio.sh caminho/relatorio.html [largura=1440] [altura=3400] [claro|escuro]
# Gera <relatorio>-print-<largura>[-escuro].png ao lado do HTML. O Chrome invisível não desenha abaixo de ~500 px:
# para "celular", use 500 e confira se nada passa da borda. O print sai sem animação (reduzir movimento),
# com os números e a barra do destaque no valor final.
# Chrome: /Applications/Google Chrome.app, ou o caminho na variável CHROME.
set -e
if [ -z "$1" ] || [ ! -f "$1" ]; then
  echo "Uso: bash print_relatorio.sh caminho/relatorio.html [largura] [altura] [claro|escuro]"
  exit 1
fi
HTML="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
L="${2:-1440}"; A="${3:-3400}"; TEMA="${4:-claro}"
C="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
if [ ! -x "$C" ]; then
  echo "Não achei o Google Chrome em: $C"
  echo "Instale o Chrome ou diga onde ele está: CHROME=/caminho/do/chrome bash print_relatorio.sh ..."
  exit 1
fi
PERFIL="$(mktemp -d "${TMPDIR:-/tmp}/chrome-print-XXXX")"
# cópia temporária que abre no modo pedido (grava a escolha antes de o script de tema ler), seja qual for o modo do Mac
SUF=""; [ "$TEMA" = "escuro" ] && SUF="-escuro"
ALVO="$(dirname "$HTML")/.print-$TEMA-$$.html"
{ echo "<script>try{localStorage.setItem('vmb-tema','$TEMA')}catch(e){}</script>"; cat "$HTML"; } > "$ALVO"
SAIDA="${HTML%.html}-print-$L$SUF.png"
rm -f "$SAIDA"
# sem animação no print: o relatório respeita "reduzir movimento" e mostra tudo no estado final
"$C" --headless=new --use-mock-keychain --disable-gpu --hide-scrollbars --user-data-dir="$PERFIL" --force-prefers-reduced-motion \
     --virtual-time-budget=4000 --window-size="$L,$A" --screenshot="$SAIDA" "file://$ALVO" 2>/dev/null || true
rm -rf "$PERFIL"
rm -f "$ALVO"
if [ ! -s "$SAIDA" ]; then
  echo "O Chrome não gerou o print. Confira se o arquivo abre no navegador."
  exit 1
fi
echo "$SAIDA"
