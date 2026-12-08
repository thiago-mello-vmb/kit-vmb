---
name: apresentacao-padrao-vmb
description: Monta palestras e apresentações em HTML no padrão visual da VMB Invest Corretora (marinho e ciano, Montserrat e Inter), com história contada em cenas com foto, viradas, transição Morph entre slides, troca sem piscar e movimento discreto (foto que se aproxima, frase que sai do desfoque, número que conta). Gera HTML de 1920×1080 que roda no navegador e um PDF. Use quando pedirem "monta uma palestra", "faz uma apresentação como a do Thiago", "deck no padrão VMB", "palestra com a minha história", "apresentação para um evento", "slides com efeito e transição", ou quiserem revisar um deck contra esse padrão. Não use para planilha, documento de texto ou PowerPoint (.pptx).
---

# Apresentação no padrão VMB

Este arquivo ensina a fazer uma apresentação igual à palestra "Eu tinha outros planos", de Thiago Dias (VMB Invest), com o mesmo padrão visual, os mesmos efeitos e as mesmas transições. Tudo aqui foi aprovado por ele, slide a slide, entre outubro e novembro de 2026.

O kit tem o motor pronto. **Não reescreva o motor: use os componentes.** A régua completa de cores, tamanhos e componentes está em `referencias/DESIGN - palestra com fotos.md`. Quando este arquivo e a régua discordarem, vale a régua.

## 1. O que tem no kit

```
apresentacao-padrao-vmb/
  SKILL.md                      este arquivo
  motor/
    closerbase.py               moldura, tokens, navegação, troca sem piscar, receitas de animação, PDF
    morph.py                    transição Morph (o mesmo objeto viaja entre dois slides)
    movimento.py                movimento da palestra (desfoque, aproximação, barra, ponto, varre, conta)
    componentes.py              capa, epígrafe, cena, virada, virada com foto, virada com quadro, parte, fecho, dados
    icones.py                   ícones de traço
    checa.py                    acha texto que estoura ou é cortado
    audita_ds.py                confere o HTML contra a régua (DESIGN.md) e tira a foto de cada slide
    render_pdf.py               transforma as páginas do PDF em PNG
  Imagens/                      logos da VMB (branca e preta)
  referencias/
    DESIGN - palestra com fotos.md        a régua da palestra (cores, tipos, componentes, fotos, movimento)
    DESIGN - decks de informação.md       a régua dos decks sem foto (estudos, comparativos)
    Como revisar contra o design system.md  o passo a passo da revisão e o prompt do revisor visual
  exemplo/
    build_exemplo.py            um catálogo vivo de todos os tipos de slide, com fotos fictícias
```

**Requisitos** (o instalador do kit já deixa tudo pronto):
- o Python do kit, `~/.venvs/kit-vmb/bin/python` (tem Pillow e PyMuPDF). Nos comandos abaixo, `$PY` é ele;
- Google Chrome, para o PDF, as fotos dos slides e a checagem. Se não for achado sozinho, defina `CHROME=/caminho/do/chrome`;
- internet na hora de apresentar: o HTML carrega as fontes Montserrat e Inter do Google Fonts.

**Para começar** (a saída vai para uma pasta de trabalho, nunca para dentro da skill):

```bash
PY="${PY:-$HOME/.venvs/kit-vmb/bin/python}"; SK="$HOME/.claude/skills/apresentacao-padrao-vmb"
"$PY" "$SK/exemplo/build_exemplo.py" "<pasta do deck>/exemplo.html" "<pasta do deck>/exemplo.pdf"
```

Abra `exemplo.html` no Chrome.
- Navegação: setas, espaço ou clique.
- `F` ou o botão "Tela cheia" põe em tela cheia.
- `N` mostra ou esconde as notas do apresentador.
- `#5` no fim do endereço abre direto no slide 5.
- `?static=1` mostra tudo parado, no estado final.

Para uma palestra nova, copie `build_exemplo.py` para a pasta do deck (ele acha o motor da skill sozinho), dê o nome `build_<nome>.py`, troque o texto e as fotos e apague os slides que não usar.

**Python 3.9:** não ponha barra invertida dentro de expressão de f-string, porque quebra o gerador.

## 2. A história vem antes do slide

**Primeiro, qual dos dois decks é:**
- **Palestra com história** (trajetória, inspiração, evento): siga esta seção inteira e a régua `referencias/DESIGN - palestra com fotos.md`.
- **Aula ou deck de informação** (explicar um produto, comparar coberturas, treinar o time): pule a entrevista emocional e as cenas com foto. Pergunte o público, o que ele precisa saber fazer depois, o tempo e o material de base. Use a régua `referencias/DESIGN - decks de informação.md` e, do exemplo, os slides de informação, de dado e de barras (12 a 14), com uma ideia por slide e o porquê antes do como.

O que faz essa palestra funcionar não é o efeito: é a história. Slide de fatos fica "frio".

**Antes de escrever, entreviste o palestrante.**
- Pergunte muito, em rodadas de quatro perguntas de múltipla escolha, sempre com a opção de responder livre.
- Cubra o racional (o que aconteceu, quando, números) e o emocional (o que sentiu, o que pesou, quem estava junto).
- Não pergunte o que já foi dito.
- Nunca invente fato, data, nome ou número. Se faltar, pergunte.

**A forma da história:**
1. **Comece pelo meio.** O primeiro slide depois da capa é a cena mais tensa, a da decisão. A última frase dele é "Para entender por quê, preciso voltar a [ano]."
2. **Jornada em capítulos.** A história segue o arco do herói, mas a tela mostra o capítulo em palavras simples ("O começo", "A virada", "Hoje"), nunca os nomes técnicos ("o chamado", "a provação"). Os capítulos vão em `define_jornada([...])`, e o marcador de pontos mostra onde estamos.
3. **Cenas com foto.** Cada fase é uma cena: o ano grande, uma frase de título e três ou quatro frases curtas. À direita, a foto de ponta a ponta.
4. **Viradas.** Entre as cenas, um slide escuro com uma ideia só: a frase curta que prepara e a frase que pesa.
5. **O que ficou.** Cada fase deixa uma ferramenta ("Método, medida e paciência"), que volta no fim como lição.
6. **Fecho que volta ao começo.** A última frase responde ao título da capa. Pausa antes do "Obrigado. Perguntas?".

**Duas estruturas que já funcionaram:**
- **Palestra de inspiração (45 min, 33 slides):** três partes ("A partida", "As provas", "A evolução") e uma cena com foto por fase. Retomar a história da empresa dentro da jornada.
- **Evento com roteiro do organizador (30 min, 25 slides):** siga a ordem que o organizador pedir, com "Parte N de 4" na tela. Por exemplo:
  1. quem é você (trajetória, certificações, como chegou ao cargo);
  2. tema central (por quê, o quê, como, para quem, ligação com a empresa);
  3. um caso real, anonimizado;
  4. o que levar daqui (aprendizados e o que faria se estivesse começando hoje).
  - **Confira o roteiro pedido ponto a ponto antes de entregar.** Em especial, se o tema central tem o tempo que merece: a trajetória costuma crescer além da conta.

**Tempo:** cena e slide de informação, cerca de 1 a 2 minutos; virada, 30 a 40 segundos. Some antes de entregar.

## 3. O padrão visual

**Cores (tokens do `closerbase.py`):**

| Papel | Cor |
|---|---|
| Fundo claro | `#F7F9FA` |
| Cartão | `#FFFFFF` |
| Tinta (título) | `#16232F` |
| Texto | `#33424E` |
| Apoio | `#6B7A86` |
| Linha | `#DCE3E8` |
| Ciano (a marca) | `#12B6D3` |
| Ciano escuro (destaque de texto no claro) | `#0A8CA3` |
| Ciano claro (fundo de caixa) | `#E3F6FA` |
| Escuro (viradas, partes, capa, fecho) | `#111A21` |
| Texto no escuro | `#C9D4DA` |
| Apoio no escuro | `#9FB0BA` |
| Discreto no escuro | `#7F919D` |
| Linha no escuro | `#2A3944` |
| Dado neutro | `#9FB3BF` |

- Sobre foto, só o degradê do escuro: `rgba(17,26,33,α)`.
- Âmbar, verde e coral existem no motor, mas não entram em palestra.
- Nada de bege.

**Tipos:**
- **Montserrat** nos títulos, frases e números grandes; **Inter** no resto.
- **Pesos** 500, 600 e 700. Nada de 300 nem de 800.
- **Itálico** só em nome de livro.

| Papel | Tamanho |
|---|---|
| Frase-símbolo (epígrafe, fecho) | 128 e 120 |
| Título da capa e da parte | 96 |
| Frase forte da virada | 78 (72 na virada com quadro) |
| Ano da cena | 78, ciano |
| Título da cena | 58 |
| Frase de abertura no escuro | 54 |
| Título de slide de informação | 52 (48 no slide denso) |
| Texto da cena | 31 (30 na cena densa) |
| Recado | 27 |
| Rótulo (eyebrow) | 21, caixa alta |
| Legenda sobre foto | 20 |
| Rodapé | 18 a 20 |

- **Destaque no texto:** `==assim==` vira ciano escuro no claro e ciano no escuro. `**assim**` vira negrito.
- **Superfícies:**
  - filete de destaque de 4 px;
  - divisória de 1 px;
  - barra de título 120×5 (capa e parte) ou 140×4 (frase);
  - sem sombra borrada (vira bloco cinza no PDF), sem vidro, sem canto arredondado.
- **Margens:**
  - 96 px na moldura e nas viradas;
  - 110 nas cenas;
  - 120 na capa e nas partes.
  - As viradas são alinhadas à esquerda de propósito. A auditoria aponta "margens diferentes" nelas; pode ignorar.

## 4. Os tipos de slide (e a função de cada um)

| Slide | Função em `componentes.py` | Como é |
|---|---|---|
| Capa | `capa(...)` com `D.add_morph` | Escura, logo, título 96, três faixas de foto à direita (o passado em tom marinho, o hoje em cor, com faixa ciano no topo). **Sem os círculos padrão.** |
| Epígrafe | `epigrafe(...)` com `D.add_morph` | Frase de um autor que o palestrante leu. As faixas da capa encolhem e viram quadros (Morph). |
| Cena | `cena(etapa, ano, título, corpo, fotos, notas)` | Texto à esquerda (marcador, ano, título, `paras([...])`, `ferramenta(...)`); foto de ponta a ponta à direita (`foto_cheia` ou mosaico). |
| Virada | `virada(etapa, linha1, linha2, notas, rot, apoio)` | Escura, sem foto, uma ideia só. |
| Virada com foto | `foto_viva("nome", ...)` na cena + `virada_foto(..., "nome", ...)` no slide seguinte, os dois com `D.add_morph` | A foto da cena abre na tela inteira, escurecida, atrás da frase. |
| Virada com quadro | `foto_viva` num mosaico + `virada_quadro(...)`, os dois com `D.add_morph` | A foto em pé abre num quadro da altura da tela, à direita. |
| Abertura de parte | `D.add(ato, "1", "Título", "apoio", "notas", "foto.jpg", foco, total=4)` | "Parte 1 de 4", título 96, foto da fase em tom marinho que entra pela direita. |
| Informação | `section(n, rótulo, notas, stack(heading(...), visual, rodape(...)), fonte)` | Moldura com cabeçalho e faixa ciano, um visual dominante, o recado embaixo e a fonte no rodapé escuro. |
| Dado | `quadrados(...)`, `numero_grande(...)`, `barras_em_pe(...)` | Gráfico concreto: "cada quadrado é um cliente". Porcentagem solta e janela móvel não funcionam. |
| Fecho | `fecho(linha1, forte, linha3, "Obrigado. Perguntas?", notas)` | Responde à capa. |

**Regras de conteúdo do slide:**
- Uma ideia por slide e um visual dominante; poucas palavras, frases curtas.
- Se não cabe, divide. Junte só quando dois slides dizem a mesma coisa.
- Tudo o que é essencial fica na tela: o palestrante não lê as notas. As notas (`data-speaker-notes`) só repetem e dão contexto.
- Sigla e termo técnico, explicados na primeira vez, para leigo total.
- Sem cara de apostila: nada de lista de tópicos num slide só. Vira vários slides, com desenho.
- Ícones só de traço (`icones.py`), nunca em bola colorida ("infantil").

## 5. Fotos

- **O rosto do palestrante sempre aparece.** Enquadre com `foco=(x, y)` (0 a 1) e `zoom=(x0, y0, x1, y1)`.
  - Nunca use foto de máscara nem foto em que a pessoa mal aparece.
  - Rosto já encostado na borda da foto original não se resolve com recorte: troque a foto.
- **Foto em pé numa faixa larga corta o rosto.** Melhor duas fotos em pé lado a lado.
- **Tela com dados, valores ou marca: sempre coberta.**
  - **Print de sistema, planilha ou portal** que entra no slide: cubra antes com a skill `fotos-e-video-vmb` (`cobrir_dados.py`: mosaico forte e conferência por leitura de texto) e use a imagem já coberta.
  - **Tela que aparece por acaso numa foto** (um monitor ao fundo): `borrar=((x0, y0, x1, y1),)`, em pixels da foto original, e confira com zoom que nada se lê.
- **A divisão entre fotos é sempre escura** (6 px, já no `cena`). A linha branca entre elas incomoda.
- **Foto ao lado de área escura:**
  - a borda some numa máscara da própria foto, com curva longa (já no `ato` e no `virada_quadro`), nunca num degradê solto por cima, que deixa um fio claro;
  - antes de usar, procure batentes, janelas e pilares claros perto da borda: no escurecimento eles viram "uma linha". Resolva com outro foco ou com `remendo`.
- **Tom marinho** (`tom=True`) só no passado: faixas da capa e fotos das partes.
- **No Morph, o mesmo nome de foto nunca muda de foco** entre os slides (o motor confere).
- **Nunca troque nem recorte foto sem o OK do palestrante.**
- **Pessoas e clientes:**
  - nome de familiar só com autorização;
  - caso de cliente sempre anonimizado: sem nome, sem valor, sem detalhe que identifique.

## 6. Movimento e transições

O pedido foi "o máximo de tecnologia e movimento, sem perder a essência ou atrapalhar a apresentação". O movimento está no **jeito** de entrar, nunca no atraso.

### As três regras (cobradas depois da primeira versão)
1. **A troca de slide não pisca.** O slide novo aparece por cima do anterior, que fica inteiro embaixo, sem deslize lateral. Já está no `closerbase.py`. Antes, os dois ficavam meio transparentes e o fundo claro aparecia no meio ("desconfortável ao olho").
2. **Nenhum efeito vem depois do texto.** Tudo começa junto com o slide, aos 0,12 s. Nada entra um por vez, nada espera clique. Ele chamou o contrário de "horrível".
3. **Diagrama se move em blocos inteiros, todos juntos.** Cada item vai com as suas partes, nunca peça por peça.

### As três camadas
- **Troca de slide** (`closerbase.py`): o slide novo por cima, em 420 ms; os elementos com `data-r` sobem juntos.
- **Morph** (`morph.py`, View Transitions do Chrome, Edge e Safari 18+), 900 ms. O mesmo objeto, em dois slides seguidos, viaja da posição e do tamanho de um para os do outro.
  - Marque os dois slides com `D.add_morph` e dê à foto o mesmo nome (`foto_viva("mar", ...)` → `virada_foto(..., "mar", ...)`).
  - A foto que viaja não leva `data-r` nem `mv-respira`.
  - Use pouco: na palestra original, foram só quatro passagens (capa → epígrafe; cena → virada com foto; mosaico → virada com quadro; e uma no fim).
  - Entre duas passagens de Morph seguidas, ponha um slide comum. Se não, a foto do primeiro par some sem par.
- **Movimento da palestra** (`movimento.py`, aplicado com `poe_movimento(caminho)` depois do `save`). Curva `cubic-bezier(.16,1,.3,1)`.

| Efeito | Classe ou atributo | Onde |
|---|---|---|
| Foto que se aproxima e para (8 s) | `mv-respira` | Fotos de ponta a ponta (já em `foto_cheia` e `ato`) |
| Frase que sai do desfoque (1,1 s) | `mv-nitida` (+ `mv-lenta` no fecho) | Título da capa e das partes, frase forte das viradas |
| Barra que se desenha (1 s) | `mv-barra` | Barras de título |
| Foto da parte entra pela direita | `mv-entra-dir` | Abertura de parte |
| Ponto da jornada acende e solta um anel | `mv-ponto` | Marcador (já em `marcador`) |
| Quadrados que varrem (1,5 s) | `data-varre="0"` | Dado (já em `quadrados`) |
| Número que conta (1,4 s) | `data-conta="0"` | Números grandes (já em `numero_grande`) |
| Barras que sobem juntas | `data-anima="cresce"` | Gráfico de barras (já em `barras_em_pe`) |

- **Até 2 animações por slide.** O recado fica parado.
- **Receitas do `closerbase.py` que não se usam neste padrão:** `um-a-um`, `centro` e `passo`, porque entram uma peça de cada vez. Para diagrama, use `org-hub`, `org-un` e `org-linhas` (em blocos).
- **Estado final:** o de cada slide é igual ao da versão parada. Em `?static=1`, no PDF e com "reduzir movimento" no sistema, nada anima.
- **Para conferir o movimento**, sirva o deck em localhost e abra num Chrome de verdade (`python3 -m http.server`). No Chrome sem janela, transição e animação não andam.

## 7. Linguagem e compliance

- Frases curtas, na primeira pessoa do palestrante, no jeito dele de falar, nunca a transcrição literal.
- Autor citado só se o palestrante leu.
- Fé, família e emoção entram como testemunho, na primeira pessoa, nunca como pregação.
- Nada de informação interna em palestra para fora da área:
  - nada de meta, resultado financeiro, remuneração ou comissão;
  - nada de promessa de rentabilidade;
  - nada de recomendar produto ("comprem X"); explicar como funciona pode.
  - Prêmio público pode.
- Vocabulário da VMB:
  - "especialista", nunca "closer";
  - "Sistema VMB", nunca "CRM";
  - nunca "blindagem patrimonial";
  - lei sempre pelo número (Lei 15.040/2024, LC 227/2026).
- Se o evento tem guia do organizador, ele manda: roteiro, tempo, regras e prazos.

## 8. Fluxo de trabalho

1. **Entrevista e roteiro** (seção 2). Mostre o roteiro, com o tempo de cada parte, antes de gerar.
2. **Gere:** `"$PY" build_minha_palestra.py saida.html saida.pdf`, que dá `D.save`, depois `poe_movimento` e depois `gerar_pdf`.
3. **Estouro:** `"$PY" "$SK/motor/checa.py" saida.html`. Precisa dar "0 com problema".
4. **Auditoria contra a régua e foto de cada slide:**

   ```bash
   "$PY" "$SK/motor/audita_ds.py" "$SK/referencias/DESIGN - palestra com fotos.md" saida.html --tela pasta_fotos --relatorio rel.md
   ```

   - Zero bloqueante para entregar.
   - "Número de slides mudou" é esperado: o número da régua é o da palestra original. Para um deck novo, copie a régua e ajuste o bloco JSON do fim.
5. **Olhe a foto de cada slide** (`pasta_fotos/01.png`...), não só o PDF. Se puder, chame um revisor visual independente com o prompt de `referencias/Como revisar contra o design system.md`.
6. **Corrija só o que desviou**, no gerador, nunca no HTML. Gere de novo e repita os passos 3 a 5.
7. **Movimento:** confira num navegador de verdade (seção 6).
8. **Entregue:**
   - o HTML (para apresentar) e o PDF (para mandar a quem for validar: o PDF não leva as notas);
   - um changelog curto: o que foi feito, o que ficou para o palestrante decidir.

## 9. Checklist antes de entregar

- [ ] O roteiro pedido está todo lá, na ordem, e cabe no tempo.
- [ ] Uma ideia por slide; nenhum slide com cara de apostila.
- [ ] Siglas e termos explicados para leigo.
- [ ] Rosto do palestrante visível em toda foto; telas com dados borradas; nenhuma linha clara entre fotos.
- [ ] Nenhum cliente identificável; nada de meta, resultado interno ou comissão.
- [ ] `checa.py`: 0 com problema. `audita_ds.py`: 0 bloqueante.
- [ ] Nenhum efeito depois do texto; troca sem piscar; Morph só onde faz sentido.
- [ ] HTML abaixo de 5 MB. Deck mais pesado do que isso já não abriu.
- [ ] Nenhum `position:relative` inline no `<section>`: empurra os slides seguintes para baixo na tela, e o PDF não mostra.
- [ ] Nenhum travessão (—) no texto do slide; use ponto, vírgula ou dois-pontos.

## 10. Erros que já custaram correção

- **Assinatura da capa comprida invadiu as faixas de foto.** Data curta ("18/01/2027"), não por extenso.
- **"Tem uma linha branca na divisão da foto":** era um degradê numa camada separada da foto. Virou máscara da própria foto. Achou num slide? Procure o mesmo defeito nos outros antes de responder: estava em quatro.
- **"Pisca quando troco de slide":** dois slides semitransparentes ao mesmo tempo. Já corrigido no motor.
- **"O organograma está desincronizado":** peças entrando separadas. Agora vai em blocos.
- **Tamanho de fonte "quase certo"** (50 em vez de 48, 29 em vez de 30): a auditoria aponta; use o tamanho da régua.
- **Reduzir slides:** proponha níveis com prévia (leve, médio, forte) e deixe o palestrante escolher. Nunca corte o que emociona: viradas, família, fecho, fotos que se abrem.
- **Mudança que o palestrante não pediu:** mostre antes e depois e publique só com o OK dele.
