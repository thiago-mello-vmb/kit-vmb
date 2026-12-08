# Pasta do Kit VMB

Esta pasta é o **Kit VMB**: ensina o Claude a fazer apresentações, PDFs, painéis, análises, fotos e vídeos no padrão e no método da VMB Invest. Quem abriu uma conversa aqui quer, quase sempre, **instalar** ou **atualizar** o kit.

## Se a pessoa pedir para instalar ou atualizar

1. Explique em até 5 linhas o que o `instalar.sh` faz:
   - copia as skills de `skills/` para `~/.claude/skills/`;
   - copia `memoria/` para `~/.claude/vmb/` e liga a memória em todas as conversas (uma linha no `~/.claude/CLAUDE.md`);
   - cria o Python do kit em `~/.venvs/kit-vmb`, baixando os pacotes de `requirements.txt` (cerca de 700 MB);
   - o que já existir com o mesmo nome vai para `~/.claude/vmb-backup/`, nada é apagado.
2. Peça o OK. Com o OK, rode `zsh instalar.sh --sim` (o instalador não consegue perguntar quando é você quem roda).
   - Se faltarem as ferramentas da Apple, ele para e pede `xcode-select --install`. Diga à pessoa para rodar esse comando no Terminal e aceitar a janela que abre; depois rode o instalador de novo.
   - Se faltar o Google Chrome, peça para instalar (google.com/chrome).
3. Rode `zsh instalar.sh --testar` e diga o resultado de cada skill. Mostre uma foto do teste (por exemplo, o PDF do documento de exemplo) para a pessoa ver o padrão.
4. Termine dizendo para **abrir uma conversa nova** (a memória e as skills só valem a partir dela) e dê 3 exemplos de pedido, tirados do `00 - COMECE AQUI.md`.

## Outros pedidos aqui

- "Confere a instalação": `zsh instalar.sh --conferir`.
- "Tira o kit": `zsh instalar.sh --remover` (move para o backup, não apaga). Peça o OK antes.
- Não edite os arquivos do kit a pedido de uma pessoa só: o kit é o padrão da casa e é mantido pela Estratégia e Risco. Sugestões vão para lá.
