# Kit VMB: como fazemos na VMB Invest com o Claude

Este kit ensina o **seu** Claude a fazer o que a Estratégia e Risco aprendeu a fazer com ele: palestras e apresentações com movimento, apostilas e relatórios em PDF, painéis, análises de dados, prints, fotos e vídeos curtos. Tudo no padrão visual da VMB e com o mesmo método de trabalho: perguntar antes, mostrar uma prévia, conferir os números e a tela, e entregar curto.

Não é uma cópia das nossas conversas. É o **como fazer**: que ferramenta usar, quando, em que padrão e o que conferir.

## O que vem no kit

| Parte | Para quê |
|---|---|
| **Memória** (`memoria/CLAUDE.md`) | O jeito VMB de trabalhar. O Claude lê em toda conversa: quando usar cada skill, o método, o visual, a linguagem da casa, as regras de dados e compliance |
| **Guias** (`memoria/guias/`) | O método com o porquê, as listas de conferência, páginas para compartilhar, como não perder trabalho, as ferramentas |
| `apresentacao-padrao-vmb` | Palestra e apresentação em HTML com movimento (como a "Eu tinha outros planos") e o PDF |
| `documento-pdf-vmb` | Apostila, estudo, relatório, guia ou comunicado: escreve em texto e sai HTML e PDF A4 |
| `painel-padrao-vmb` | Painel (dashboard) na "moldura VMB", com claro e escuro, que abre com dois cliques |
| `analise-de-dados-vmb` | O que os números mostram: limpeza, tendência, ranking, previsão, relatório |
| `fotos-e-video-vmb` | Print com dado coberto, foto enquadrada no rosto, formatos de post, vídeo curto |

## Antes de instalar

- Um **Mac**.
- O **app Claude** instalado e com login, usando a **aba Code** (Claude Code).
- O **Google Chrome** (é ele que gera os PDFs e as fotos de conferência).
- Internet e cerca de **1 GB** livre (o Python do kit baixa os pacotes uma vez).
- As **ferramentas da Apple** (python3, git). Se não tiver, o instalador avisa e pede para rodar no Terminal:

```bash
xcode-select --install
```

## Como instalar (5 minutos)

**Jeito fácil, pelo Claude:**
1. Copie a pasta do kit para o seu Mac (ou use direto do Google Drive).
2. Abra o app Claude, vá na aba **Code** e escolha a **pasta do kit** como pasta de trabalho.
3. Escreva: **"instala o kit"**. O Claude explica o que vai fazer e pede o seu OK. Aprove os comandos.
4. No fim, ele roda os testes e mostra o resultado.
5. **Abra uma conversa nova.** A memória e as skills valem a partir dela.

**Jeito manual, pelo Terminal** (na pasta do kit):

```bash
zsh instalar.sh
```

Para conferir depois, em qualquer pasta:

```bash
zsh ~/.claude/vmb/conferir.sh
```

## Como pedir

Diga o que quer, para quem é e, se tiver, mande o material de base. O Claude pergunta o resto em rodadas curtas de múltipla escolha.

| Você quer | Exemplo de pedido | O que mandar junto |
|---|---|---|
| Palestra | "Monta uma palestra de 30 minutos para os estagiários sobre a minha trajetória, no padrão da do Thiago" | As fotos (com o seu rosto à vista) e o roteiro do evento, se houver |
| Apresentação de estudo | "Faz um deck comparando as coberturas de doença grave de duas seguradoras" | As condições gerais ou a planilha |
| Apostila ou relatório | "Transforma essas anotações numa apostila em PDF para os assessores" | O texto, mesmo bagunçado |
| Painel | "Monta um painel da produção do meu time, para eu acompanhar no celular" | A planilha exportada, sem nome nem CPF de cliente |
| Análise | "O que esses números mostram? Como fecha o ano?" | A planilha ou o CSV |
| Print para material | "Cobre os dados desse print do portal para eu usar no slide" | O print |
| Foto ou post | "Recorta essa foto para o Instagram, em 4:5 e para os Stories" | A foto original (não a do WhatsApp) |
| Vídeo curto | "Edita esse vídeo para Reels, com legenda" | O arquivo original da câmera |
| Link para mandar | "Publica o painel para eu mandar o link no grupo" | Nada: o Claude publica e você compartilha |

## O que esperar do Claude

- **Perguntas antes**, em rodadas de até quatro, e uma **prévia** (roteiro, esqueleto, sumário) antes do trabalho grande.
- **Premissas escritas** no topo de todo estudo com conta, para você confirmar.
- **Conferência antes de entregar:** os números com a fonte, a foto de cada slide ou página, os modos claro e escuro do painel, o celular.
- **Entrega curta:** o que foi feito, o que foi conferido, o que ficou para você decidir.
- **Arquivos na pasta combinada**, nunca só numa pasta temporária.

## Regras que valem para todos

- **Dado de cliente** (nome, CPF, telefone, e-mail, valores de apólice) não entra em material, no Drive compartilhado nem em link. Para analisar, ele fica no seu Mac, em `Documentos/Análises VMB/`.
- **Comissão e repasse** não entram em material de treinamento nem no que vai para o time ou para o cliente.
- **Print de sistema** só com os dados cobertos e conferidos.
- **Sistemas da VMB:** só leitura. Quem faz o login é você; o Claude nunca digita senha.
- **Link publicado** é privado até você compartilhar. Não publique o que não pode circular.
- "Especialista", nunca "closer". "Sistema VMB", nunca "CRM".

## Atualizar, conferir, remover

- **Versão nova do kit:** rode o instalador de novo. O que havia vai para `~/.claude/vmb-backup/`.
- **Testar as skills:** `zsh instalar.sh --testar` (as saídas vão para `Documentos/Kit VMB - teste/`).
- **Remover:** `zsh instalar.sh --remover` (move para o backup; nada é apagado).

## Problemas comuns

| Problema | O que fazer |
|---|---|
| "Não achei o Google Chrome" | Instale o Chrome em Aplicativos. Se ele estiver em outro lugar, peça ao Claude para usar a variável `CHROME` |
| O instalador para em "ferramentas da Apple" | Rode `xcode-select --install`, aceite a janela e rode o instalador de novo |
| Falha ao instalar os pacotes do Python | Confira a internet e rode o instalador de novo; ele continua de onde parou |
| O Claude não segue o padrão | Confira se abriu uma **conversa nova** depois de instalar e rode `zsh ~/.claude/vmb/conferir.sh` |
| O PDF saiu com letra diferente | O PDF baixa as fontes Montserrat e Inter na hora de gerar: confira a internet |

Dúvidas e sugestões de melhoria: Estratégia e Risco da VMB Invest (Thiago Dias). O padrão é da casa: mudanças entram no kit e chegam a todos na próxima versão.

Versão do kit: veja o arquivo `VERSAO`.
