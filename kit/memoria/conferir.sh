#!/bin/zsh
# Kit VMB: confere o que está instalado neste Mac. Não muda nada.
# Uso: zsh ~/.claude/vmb/conferir.sh
CL="$HOME/.claude"; SK="$CL/skills"; MEM="$CL/vmb"; VENV="$HOME/.venvs/kit-vmb"
CHROME_MAC="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FALTAS=0
ok()    { print -P "  %F{green}ok%f     $1"; }
falta() { print -P "  %F{red}falta%f  $1"; FALTAS=$((FALTAS+1)); }
opc()   { print -P "  %F{yellow}opcional%f $1"; }

print "Kit VMB $(cat "$MEM/VERSAO" 2>/dev/null || echo '(sem versão)'): conferência"

if [[ "$(uname)" == Darwin ]]; then ok "macOS $(sw_vers -productVersion)"; else falta "isto não é um Mac: o kit foi feito para macOS"; fi

if xcode-select -p >/dev/null 2>&1; then ok "ferramentas de linha de comando da Apple (python3, git, swift)"
else falta "ferramentas de linha de comando da Apple. No Terminal: xcode-select --install"; fi

if /usr/bin/python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then ok "python3 $(/usr/bin/python3 -c 'import platform; print(platform.python_version())')"
else falta "python3 3.9 ou mais novo"; fi

CH="${CHROME:-$CHROME_MAC}"
if [[ -x "$CH" ]]; then ok "Google Chrome"; else falta "Google Chrome (baixe em google.com/chrome) ou defina CHROME=/caminho/do/chrome"; fi

if [[ -x "$VENV/bin/python" ]]; then
  if "$VENV/bin/python" -c 'import PIL, fitz, markdown, pandas, numpy, matplotlib, openpyxl, cv2' >/dev/null 2>&1; then ok "Python do kit em ~/.venvs/kit-vmb, com os pacotes"
  else falta "pacotes do Python do kit. Rode de novo o instalar.sh da pasta do kit (caminho no fim desta lista)"; fi
else falta "Python do kit (~/.venvs/kit-vmb). Rode o instalar.sh da pasta do kit (caminho no fim desta lista)"; fi

if [[ -f "$MEM/CLAUDE.md" ]]; then ok "memória em ~/.claude/vmb"; else falta "memória em ~/.claude/vmb"; fi
if grep -qF '@~/.claude/vmb/CLAUDE.md' "$CL/CLAUDE.md" 2>/dev/null; then ok "memória ligada no ~/.claude/CLAUDE.md"
else falta "a linha @~/.claude/vmb/CLAUDE.md no ~/.claude/CLAUDE.md"; fi

for s in ${(f)"$(cat "$MEM/skills.txt" 2>/dev/null)"}; do
  [[ -z "$s" ]] && continue
  if [[ -f "$SK/$s/SKILL.md" ]]; then ok "skill $s"; else falta "skill $s"; fi
done

if command -v ffmpeg >/dev/null 2>&1; then ok "ffmpeg (vídeo)"; else opc "ffmpeg: só para vídeo. Com o Homebrew: brew install ffmpeg"; fi

ORIG="$(cat "$MEM/ORIGEM" 2>/dev/null)"
[[ -n "$ORIG" ]] && print "  Pasta de onde o kit foi instalado: $ORIG"
if (( FALTAS == 0 )); then print -P "%F{green}Tudo certo.%f Abra uma conversa nova no Claude para a memória valer."
else print -P "%F{red}$FALTAS item(ns) faltando.%f Veja acima o que fazer."; fi
exit $(( FALTAS > 0 ))
