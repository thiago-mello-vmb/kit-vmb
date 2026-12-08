#!/bin/bash
# Confere o Python da skill analise-de-dados-vmb.
# Usa a variável PY, se existir; senão o Python do kit (~/.venvs/kit-vmb).
# Uso: bash ~/.claude/skills/analise-de-dados-vmb/scripts/checar_ambiente.sh
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PY:-$HOME/.venvs/kit-vmb/bin/python}"

if [ ! -x "$PY" ]; then
  echo "O Python do kit não foi encontrado (procurei em $PY)."
  echo "O jeito mais simples é rodar de novo o instalador do kit (instalar.sh)."
  echo "Para criar só o Python, com o OK da pessoa, cole no Terminal:"
  echo "  /usr/bin/python3 -m venv ~/.venvs/kit-vmb"
  echo "  ~/.venvs/kit-vmb/bin/python -m pip install -U pip"
  echo "  ~/.venvs/kit-vmb/bin/python -m pip install \"pandas>=2.1\" numpy scipy \"statsmodels>=0.13\" scikit-learn matplotlib seaborn openpyxl \"pingouin>=0.5.3,<0.6\""
  exit 1
fi

SKILL_SCRIPTS="$AQUI" "$PY" - <<'EOF'
import importlib, os, sys
mods = ["pandas", "numpy", "scipy", "statsmodels", "sklearn", "matplotlib", "seaborn", "openpyxl", "pingouin"]
falta = []
for m in mods:
    try:
        v = importlib.import_module(m).__version__
        print("ok    %-12s %s" % (m, v))
    except Exception as e:
        falta.append(m)
        print("FALTA %-12s %s" % (m, e))
if sys.version_info < (3, 9):
    falta.append("python")
    print("FALTA Python 3.9 ou mais novo (este é %s)" % sys.version.split()[0])
sys.path.insert(0, os.environ["SKILL_SCRIPTS"])
try:
    import analista  # noqa: F401
    print("ok    analista.py (kit de funções)")
except Exception as e:
    falta.append("analista.py")
    print("FALTA analista.py: %s" % e)
print("Python", sys.version.split()[0], "em", sys.executable)
pacotes = [{"sklearn": "scikit-learn"}.get(m, m) for m in falta if m not in ("analista.py", "python")]
if pacotes:
    print("\nFaltam pacotes. Com o OK da pessoa, cole no Terminal:")
    print("  " + sys.executable + " -m pip install " + " ".join(pacotes))
sys.exit(1 if falta else 0)
EOF
