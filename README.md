# Kit VMB nas sessões do Claude Code na nuvem

`kit/` é o Kit VMB original. `instalar-linux.sh` instala o kit no Linux das sessões na nuvem: skills, memória sempre ativa, Python do kit, Montserrat, zsh e Chrome.

Script de configuração do ambiente:

```bash
if [ -d kit-vmb ]; then bash kit-vmb/instalar-linux.sh; fi
```

Atualizar para uma versão nova do kit: substitua a pasta `kit/` pela nova, faça commit e push.
