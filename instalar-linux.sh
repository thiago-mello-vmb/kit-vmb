#!/bin/bash
# Kit VMB nas sessões do Claude Code na nuvem (Linux).
# Faz o mesmo que o kit/instalar.sh faz no Mac:
#   - copia as skills de kit/skills/ para ~/.claude/skills/
#   - copia kit/memoria/ para ~/.claude/vmb/ e liga a memória em todas as conversas (~/.claude/CLAUDE.md)
#   - cria o Python do kit em ~/.venvs/kit-vmb com kit/requirements.txt
# E acrescenta o que o Linux precisa: zsh (os testes do kit são em zsh), a fonte Montserrat
# onde os scripts de vídeo procuram (~/Library/Fonts) e a variável CHROME apontando para o Chrome do Linux.
#
# Roda sozinho no script de configuração do ambiente, a cada sessão nova. Nunca para a sessão:
# se um passo falhar, avisa no registro e segue.
#
# Uso:  bash instalar-linux.sh            instala
#       bash instalar-linux.sh --testar   roda o teste de cada skill (saídas em /tmp/kit-vmb-teste/)
set -u
RAIZ="$(cd "$(dirname "$0")" && pwd)"
KIT="$RAIZ/kit"
CL="$HOME/.claude"; SK="$CL/skills"; MEM="$CL/vmb"; VENV="$HOME/.venvs/kit-vmb"
LINHA='@~/.claude/vmb/CLAUDE.md'
LOG=/tmp/kit-vmb-instalacao.log
aviso() { echo "  aviso: $*" | tee -a "$LOG"; }
ok()    { echo "  ok: $*" | tee -a "$LOG"; }
: > "$LOG"
echo "Kit VMB $(cat "$KIT/VERSAO" 2>/dev/null): instalação no Linux" | tee -a "$LOG"

acha_chrome() {
  for c in "${CHROME:-}" "$(command -v google-chrome)" "$(command -v chromium)" /opt/pw-browsers/chromium; do
    [ -n "$c" ] && [ -x "$c" ] && { echo "$c"; return; }
  done
}

if [ "${1:-}" = "--testar" ]; then
  OUT=/tmp/kit-vmb-teste; mkdir -p "$OUT"; FAL=0
  export PY="$VENV/bin/python" CHROME="$(acha_chrome)"
  for d in "$SK"/*/; do
    s=$(basename "$d"); T="$d/teste.sh"
    grep -qx "$s" "$MEM/skills.txt" 2>/dev/null && [ -f "$T" ] || continue
    printf "  %s ... " "$s"
    if [ "$s" = fotos-e-video-vmb ]; then
      # O teste do kit começa pela leitura de texto do Mac (Apple Vision), que não existe no Linux,
      # e para ali. Aqui rodam só as partes que valem no Linux: foto e vídeo.
      CMD=("$PY" -I -c 'import sys,runpy
from pathlib import Path
d,o=sys.argv[1],Path(sys.argv[2]); sys.path.insert(0,d); o.mkdir(parents=True,exist_ok=True)
m=runpy.run_path(d+"/teste.py",run_name="kit")
m["teste_foto"](o); m["teste_video"](o)
print("falhas:",m["FALHAS"]); sys.exit(1 if m["FALHAS"] else 0)' "$d/scripts" "$OUT/$s")
    else
      CMD=(zsh "$T" "$OUT/$s")
    fi
    if timeout 600 "${CMD[@]}" > "$OUT/$s.log" 2>&1; then echo ok; else echo "falhou (veja $OUT/$s.log)"; FAL=$((FAL+1)); fi
  done
  echo "  (no Linux não há leitura de texto nem transcrição da Apple: cobrir dados só com --regiao)"
  echo "Saídas em $OUT"; exit $(( FAL > 0 ))
fi

# 1. Pacotes do sistema: zsh e Montserrat
if ! command -v zsh >/dev/null || [ ! -f /usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf ]; then
  export DEBIAN_FRONTEND=noninteractive
  # confdef/confold: mantém arquivos de configuração já existentes (ex.: /etc/zsh/zshrc) sem perguntar
  APT_OPC=(-y -q -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold)
  apt-get install "${APT_OPC[@]}" zsh fonts-montserrat </dev/null >>"$LOG" 2>&1 || \
    { apt-get update -q >>"$LOG" 2>&1 && apt-get install "${APT_OPC[@]}" zsh fonts-montserrat </dev/null >>"$LOG" 2>&1; } || \
    aviso "não consegui instalar zsh e Montserrat (os testes e os títulos de vídeo dependem deles)"
fi
command -v zsh >/dev/null && ok "zsh"
if ls /usr/share/fonts/truetype/montserrat/*.ttf >/dev/null 2>&1; then
  mkdir -p "$HOME/Library/Fonts" && ln -sf /usr/share/fonts/truetype/montserrat/*.ttf "$HOME/Library/Fonts/" && ok "Montserrat em ~/Library/Fonts"
fi

# 2. Skills
SKILLS=()
for d in "$KIT"/skills/*/; do
  [ -f "$d/SKILL.md" ] || continue
  s=$(basename "$d"); SKILLS+=("$s")
  mkdir -p "$SK" && rm -rf "${SK:?}/$s" && cp -r "$d" "$SK/$s" || aviso "falhou ao copiar a skill $s"
done
ok "skills: ${SKILLS[*]}"

# 3. Memória, sempre ligada
rm -rf "$MEM" && cp -r "$KIT/memoria" "$MEM" || aviso "falhou ao copiar a memória"
cp "$KIT/VERSAO" "$MEM/VERSAO" 2>/dev/null
printf '%s\n' "${SKILLS[@]}" > "$MEM/skills.txt"
echo "$KIT" > "$MEM/ORIGEM"
mkdir -p "$CL"
if ! grep -qF "$LINHA" "$CL/CLAUDE.md" 2>/dev/null; then
  printf '\n# Kit VMB: como fazemos na VMB Invest\n%s\n' "$LINHA" >> "$CL/CLAUDE.md"
fi
ok "memória ligada em ~/.claude/CLAUDE.md"

# 4. Chrome para PDFs e fotos de conferência
CH="$(acha_chrome)"
if [ -n "$CH" ]; then
  for f in "$HOME/.bashrc" "$HOME/.profile" "$HOME/.zshrc"; do
    grep -q '^export CHROME=' "$f" 2>/dev/null || echo "export CHROME=\"$CH\"" >> "$f"
  done
  ok "Chrome: $CH"
else
  aviso "não achei Chrome nem Chromium: PDFs e fotos de conferência não vão sair"
fi

# 5. Python do kit
if [ -x "$VENV/bin/python" ] || python3 -m venv "$VENV" >>"$LOG" 2>&1; then
  "$VENV/bin/python" -m pip install -q --upgrade pip >>"$LOG" 2>&1
  if "$VENV/bin/python" -m pip install -q -r "$KIT/requirements.txt" >>"$LOG" 2>&1; then ok "Python do kit em $VENV"
  else aviso "falhou a instalação dos pacotes do Python (veja $LOG)"; fi
else
  aviso "não consegui criar o Python do kit"
fi

echo "Pronto. Registro em $LOG" | tee -a "$LOG"
exit 0
