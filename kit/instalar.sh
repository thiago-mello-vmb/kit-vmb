#!/bin/zsh
# Kit VMB: instala as skills, a memória e o Python do kit no Mac de quem roda.
#
# Uso (na pasta do kit):
#   zsh instalar.sh               instala tudo, perguntando antes de cada passo
#   zsh instalar.sh --sim         instala tudo sem perguntar (o Claude usa depois do OK no chat)
#   zsh instalar.sh --sem-python  instala skills e memória, sem criar o Python do kit
#   zsh instalar.sh --conferir    só confere o que está instalado
#   zsh instalar.sh --testar      roda o teste de cada skill e grava em ~/Documents/Kit VMB - teste/
#   zsh instalar.sh --remover     tira as skills e a memória do kit (vão para um backup) e desliga a memória
#
# O que já existir com o mesmo nome vai para ~/.claude/vmb-backup/<data e hora>/ antes de ser trocado.
# Nada é apagado.
set -u
KIT="${0:A:h}"
VERSAO="$(cat "$KIT/VERSAO" 2>/dev/null || echo '?')"
CL="$HOME/.claude"; SK="$CL/skills"; MEM="$CL/vmb"; VENV="$HOME/.venvs/kit-vmb"
BK="$CL/vmb-backup/$(date +%Y-%m-%d_%H%M%S)"
LINHA='@~/.claude/vmb/CLAUDE.md'
SIM=0; CONFERIR=0; SEMPY=0; TESTAR=0; REMOVER=0
for a in "$@"; do
  case "$a" in
    --sim) SIM=1;; --conferir) CONFERIR=1;; --sem-python) SEMPY=1;; --testar) TESTAR=1;; --remover) REMOVER=1;;
    *) print "Opção desconhecida: $a (veja o começo do instalar.sh)"; exit 2;;
  esac
done

pergunta() {
  [[ $SIM == 1 ]] && return 0
  printf "%s [s/n] " "$1"; read -r r
  [[ "$r" == [sSyY]* ]]
}
passo() { print -P "\n%F{cyan}== $1%f"; }
guarda() {  # move para o backup o que existir (nunca apaga)
  [[ -e "$1" ]] || return 0
  mkdir -p "$BK"; mv "$1" "$BK/"; print "   (o que havia foi para $BK/${1:t})"
}
SKILLS=(${(f)"$(cd "$KIT/skills" && for d in */; do [[ -f "$d/SKILL.md" ]] && print "${d%/}"; done)"})

# ---------- só conferir ----------
if [[ $CONFERIR == 1 ]]; then
  if [[ -f "$MEM/conferir.sh" ]]; then exec zsh "$MEM/conferir.sh"; else exec zsh "$KIT/memoria/conferir.sh"; fi
fi

# ---------- testar ----------
if [[ $TESTAR == 1 ]]; then
  OUT="$HOME/Documents/Kit VMB - teste"; mkdir -p "$OUT"
  if [[ -x "$VENV/bin/python" ]]; then PY="$VENV/bin/python"; else PY="${PY:-python3}"; fi
  export PY
  FAL=0
  for s in $SKILLS; do
    T="$SK/$s/teste.sh"
    [[ -f "$T" ]] || T="$KIT/skills/$s/teste.sh"
    if [[ -f "$T" ]]; then
      print -n "  $s ... "
      if zsh "$T" "$OUT/$s" > "$OUT/$s.log" 2>&1; then print -P "%F{green}ok%f"; else print -P "%F{red}falhou%f (veja $OUT/$s.log)"; FAL=$((FAL+1)); fi
    fi
  done
  print "Saídas em: $OUT"
  exit $(( FAL > 0 ))
fi

# ---------- remover ----------
if [[ $REMOVER == 1 ]]; then
  pergunta "Tirar as skills e a memória do Kit VMB deste Mac (vão para $BK)?" || exit 0
  for s in $SKILLS; do guarda "$SK/$s"; done
  guarda "$MEM"
  if [[ -f "$CL/CLAUDE.md" ]] && grep -qF "$LINHA" "$CL/CLAUDE.md"; then
    mkdir -p "$BK"; cp "$CL/CLAUDE.md" "$BK/CLAUDE.md.antes"
    grep -vF -e "$LINHA" -e "# Kit VMB" "$CL/CLAUDE.md" > "$CL/CLAUDE.md.novo" && mv "$CL/CLAUDE.md.novo" "$CL/CLAUDE.md"
    print "   memória desligada no ~/.claude/CLAUDE.md (cópia em $BK/CLAUDE.md.antes)"
  fi
  print "Pronto. O Python do kit continua em $VENV (apague a pasta se quiser liberar espaço)."
  exit 0
fi

# ---------- instalar ----------
print -P "%F{cyan}Kit VMB $VERSAO%f: como fazemos na VMB Invest com o Claude"
print "Pasta do kit: $KIT"

passo "1. Conferir o Mac"
if [[ "$(uname)" != Darwin ]]; then print "Este kit foi feito para macOS."; exit 1; fi
if ! xcode-select -p >/dev/null 2>&1; then
  print "Faltam as ferramentas de linha de comando da Apple (python3, git, swift)."
  print "Rode no Terminal:  xcode-select --install   e depois rode este instalador de novo."
  exit 1
fi
print "   ok: macOS $(sw_vers -productVersion), ferramentas da Apple"
if [[ ! -x "${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}" ]]; then
  print "   aviso: não achei o Google Chrome. Os PDFs e as fotos de conferência precisam dele (google.com/chrome)."
fi

passo "2. Skills (em ~/.claude/skills/)"
print "   ${(j:, :)SKILLS}"
if pergunta "Instalar ou atualizar estas ${#SKILLS} skills?"; then
  mkdir -p "$SK"
  for s in $SKILLS; do
    guarda "$SK/$s"
    ditto "$KIT/skills/$s" "$SK/$s"
    find "$SK/$s" -name '.DS_Store' -delete 2>/dev/null
    print "   ok: $s"
  done
fi

passo "3. Memória (em ~/.claude/vmb/)"
if pergunta "Instalar a memória do kit e ligá-la em todas as conversas (uma linha no ~/.claude/CLAUDE.md)?"; then
  guarda "$MEM"
  ditto "$KIT/memoria" "$MEM"
  find "$MEM" -name '.DS_Store' -delete 2>/dev/null
  print "$VERSAO" > "$MEM/VERSAO"
  print -l $SKILLS > "$MEM/skills.txt"
  print -r -- "$KIT" > "$MEM/ORIGEM"
  mkdir -p "$CL"
  if ! grep -qF "$LINHA" "$CL/CLAUDE.md" 2>/dev/null; then
    [[ -f "$CL/CLAUDE.md" ]] && { mkdir -p "$BK"; cp "$CL/CLAUDE.md" "$BK/CLAUDE.md.antes"; }
    print "\n# Kit VMB ($(date +%d/%m/%Y)): como fazemos na VMB Invest\n$LINHA" >> "$CL/CLAUDE.md"
    print "   ok: memória ligada no ~/.claude/CLAUDE.md"
  else
    print "   ok: a memória já estava ligada"
  fi
fi

passo "4. Python do kit (em ~/.venvs/kit-vmb)"
if [[ $SEMPY == 1 ]]; then
  print "   pulado (--sem-python)"
else
  print "   Baixa da internet os pacotes de requirements.txt (cerca de 700 MB, alguns minutos)."
  if pergunta "Criar ou atualizar o Python do kit?"; then
    [[ -x "$VENV/bin/python" ]] || /usr/bin/python3 -m venv "$VENV" || { print "Não consegui criar o ambiente."; exit 1; }
    "$VENV/bin/python" -m pip install --quiet --upgrade pip
    if "$VENV/bin/python" -m pip install --quiet -r "$KIT/requirements.txt"; then print "   ok: pacotes instalados"
    else print "   Falhou a instalação dos pacotes. Veja a mensagem acima e rode de novo."; exit 1; fi
  fi
fi

passo "5. Conferência"
if [[ -f "$MEM/conferir.sh" ]]; then zsh "$MEM/conferir.sh"; else zsh "$KIT/memoria/conferir.sh"; fi
print "\nPara testar cada skill:  zsh \"$KIT/instalar.sh\" --testar"
print "Abra uma conversa nova no Claude (aba Code) para a memória e as skills valerem."
