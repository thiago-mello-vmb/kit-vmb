# Repositório do Kit VMB (sessões na nuvem)

Este repositório guarda o **Kit VMB** para as sessões do Claude Code na nuvem. A pasta `kit/` é o kit original, como a Estratégia e Risco distribui. O `instalar-linux.sh` instala o kit em toda sessão nova, pelo script de configuração do ambiente. Por isso as skills e a memória da VMB já estão ativas: a memória está em `~/.claude/vmb/CLAUDE.md`, ligada pelo `~/.claude/CLAUDE.md`.

## Regras deste repositório

- **Não edite `kit/`** a pedido de uma pessoa só. Versão nova do kit: troque a pasta `kit/` inteira pela nova, faça commit e push. A próxima sessão já instala a versão nova.
- **Nunca faça commit de trabalho nem de dado de cliente** (planilhas, prints, fotos, vídeos, relatórios). Este repositório é só o kit.
- **A sessão na nuvem é temporária.** O que for feito aqui some quando a sessão termina. Entregue o arquivo à pessoa ou publique um link privado (página/artifact) para ela compartilhar. Não confie em `~/Documents` nem em pasta temporária para guardar.
- O kit foi escrito para Mac. Aqui (Linux) vale tudo, com estas diferenças:
  - O Chrome é o do Linux; a variável `CHROME` já aponta para ele.
  - **Não funcionam** as ferramentas da Apple (`visao.swift` e `fala.swift`): a leitura automática de texto para cobrir dados (`cobrir_dados.py --auto` e `--padrao`), a transcrição da fala para legenda e o recorte de rosto e pessoa pelo Apple Vision. Use `--regiao`, com as áreas marcadas à mão, e confira a imagem coberta olhando para ela. Legenda: peça o texto à pessoa ou transcreva por outro meio que ela aprovar.
- Conferir a instalação: `cat /tmp/kit-vmb-instalacao.log`. Testar as skills: `bash instalar-linux.sh --testar`.
