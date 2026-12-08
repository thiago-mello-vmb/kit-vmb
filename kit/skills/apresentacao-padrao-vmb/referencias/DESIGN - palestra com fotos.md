# Design system · palestra com fotos (padrão VMB)

A régua visual das palestras com história e fotos. Saiu da palestra "Eu tinha outros planos" (VMB Invest, novembro de 2026), aprovada slide a slide, e foi escrita aqui sem o conteúdo pessoal dela: só o padrão.

É a régua da revisão contra o design system (`Como revisar contra o design system.md`). O script `motor/audita_ds.py` lê o bloco de regras no fim deste arquivo.

**Para um deck novo:** copie este arquivo para a pasta do deck, ajuste o bloco JSON do fim (nome e número de slides) e registre nele as exceções que o palestrante aprovar.

## 1. Fontes da verdade, em ordem

1. **Este arquivo.** Se o código e este arquivo discordarem, vale este arquivo, e o código é que está com desvio. A exceção é uma mudança que o palestrante pediu depois: nesse caso, atualize este arquivo primeiro.
2. **Os tokens do `closerbase.py`** (`BG`, `CARD`, `INK`, `BODY`, `MUTED`, `LINE`, `C`, `CD`, `CL`, `DARK`) e as funções da moldura. Quando uma função aparece duas vezes no `closerbase.py` (`heading`, `label`, `card`, `rodape`...), vale a **última** definição.
3. **O `componentes.py`**: os componentes da palestra (capa, epígrafe, cena, virada, parte, fecho).
4. **O HTML gerado e o motor** (o JS do `closerbase.py` e o `morph.py`).

**Ignore na revisão:** a barra de botões (HUD), as notas do apresentador (`data-speaker-notes`) e o CSS de impressão.

## 2. Cores

| Papel | Valor | Onde |
|---|---|---|
| Fundo claro (`BG`) | `#F7F9FA` | slides de informação e cenas claras |
| Cartão (`CARD`) | `#FFFFFF` | cartões, sempre com o contorno `SOMBRA` |
| Tinta (`INK`) | `#16232F` | títulos e texto forte no claro |
| Texto (`BODY`) | `#33424E` | texto corrido no claro |
| Apoio (`MUTED`) | `#6B7A86` | rótulos, legendas e fontes no claro |
| Linha (`LINE`) | `#DCE3E8` | divisórias de lista e contorno de cartão |
| Ciano (`C`) | `#12B6D3` | a cor da marca: destaque, filetes, barras, ponto de agora |
| Ciano escuro (`CD`) | `#0A8CA3` | destaque de texto no fundo claro (o `==...==`) e rótulos |
| Ciano claro (`CL`) | `#E3F6FA` | fundo da caixa "A ferramenta que ficou" e do "Hoje" |
| Escuro (`DARK`) | `#111A21` | viradas, partes, capa, fecho e cartão de destaque |
| Branco | `#FFFFFF` | texto forte no escuro |
| Texto no escuro | `#C9D4DA` | texto corrido e frase de abertura no escuro |
| Apoio no escuro | `#9FB0BA` | apoio das viradas, fonte no rodapé, autor da epígrafe |
| Discreto no escuro | `#7F919D` | número do slide no escuro, assinatura da capa, "Obrigado. Perguntas?" |
| Linha no escuro | `#2A3944` | divisórias no escuro e linha do cabeçalho escuro |
| Ponto apagado no escuro | `#3A4A55` | paradas futuras do marcador da jornada, no escuro |
| Ponto apagado no claro | `#C5D0D7` | paradas futuras do marcador da jornada, no claro |
| Dado neutro | `#9FB3BF` | quadrados e barras que não estão em destaque |
| Traço de diagrama | `#B8C6CF` | linhas de organograma |

**Sobre foto, só degradê do escuro:** `rgba(17,26,33,α)`. Nada de outra cor por cima de foto.

`AMBAR`, `VERDE` e `CORAL` existem no `closerbase.py`, mas **não** entram em palestra.

## 3. Tipos

- **Montserrat** (`Montserrat,Inter,sans-serif`): títulos, frases das viradas, anos e números grandes.
- **Inter** (`Inter,sans-serif`): texto corrido, rótulos, legendas, fontes e números de slide.
- **Pesos:** 500, 600 e 700. Nada de 800 nem 300.
- **Itálico:** só no nome de livro (`*A psicologia financeira*`).

### Papéis tipográficos (não invente outros)

| Papel | Fonte | Tamanho | Peso | Cor |
|---|---|---|---|---|
| Frase-símbolo (epígrafe e fecho) | Montserrat | 128 (epígrafe) e 120 (fecho) | 700 | branco, destaque em `C` |
| Título da capa e da parte | Montserrat | 96 | 700 | branco |
| Frase forte da virada | Montserrat | 78; **72 só na virada com quadro** (coluna estreita) | 700 | branco, destaque em `C` |
| Ano da cena | Montserrat | 78 | 600 | `C` |
| Linha 1 do fecho | Montserrat | 64 | 500 | `#9FB0BA` |
| Título da cena | Montserrat | 58 | 700 | `INK` (branco no escuro), destaque em `CD` (em `C` no escuro) |
| Frase de abertura no escuro | Montserrat | 54 (viradas e epígrafe); 36 (subtítulo da capa) | 500 | `#C9D4DA`, destaque em `C` 700 |
| Título de slide de informação | Montserrat | **52**; **48** nos slides densos | 700 | `INK`, destaque em `CD` |
| Rótulo do título (eyebrow) | Inter, caixa alta | 21, espaço 0,16em | 700 | `CD` |
| Texto da cena | Inter | 31, entrelinha 1,42 | 400 | `BODY` (`#C9D4DA` no escuro) |
| Texto do slide de informação | Inter | 30 (cenas densas e lado de gráfico) | 400 | `BODY` |
| Recado (rodapé do conteúdo) | Inter | 27 | 400 | `INK` |
| Rótulo pequeno | Inter, caixa alta | 19, espaço 0,14em (0,16em no marcador da jornada) | 700 | `MUTED`, `CD` ou `C` |
| Rótulo "Parte N" | Inter, caixa alta | 22, espaço 0,18em | 700 | `C` |
| Legenda sobre foto | Inter | 20, entrelinha 1,3 | 400 | branco, com degradê de baixo |
| Legenda embaixo da foto | Inter | 19 | 400 | `MUTED` |
| Fonte no rodapé da moldura | Inter | 20 | 400 | `#9FB0BA` |
| Rodapé da cena (número e fonte) | Inter | 18 | 400 | `MUTED` (`#7F919D` no escuro) |
| Número do slide no escuro, solto | Inter | 20 | 400 | `#7F919D` |

Os números grandes são Montserrat 700, espaço -0,02em, no tamanho que o componente pede (`numero_grande`, cartões de número).

**Regra do destaque:** texto corrido em destaque no claro vai em `CD`; no escuro, em `C`. Número de destaque (o ano da cena, a numeração de listas) fica em `C` mesmo no claro, porque é grande.

**Exceções:** desenho reduzido dentro de um slide (um organograma em SVG, por exemplo) pode ter texto interno menor que a régua. Registre a exceção aqui, com o slide, para a auditoria não cobrar de novo.

## 4. Componentes

| Componente | Como é |
|---|---|
| **Capa** | Fundo escuro. À esquerda: logo branca, rótulo, título 96, barra 120×5 ciano, subtítulo 36, assinatura 19 em `#7F919D` (data curta, nunca por extenso: a longa invade as fotos). À direita: três faixas de foto (o passado em tom marinho, o hoje em cor, com faixa ciano de 6 px no topo). Sem os círculos padrão e sem anos. |
| **Epígrafe** | Fundo escuro. A frase do autor em 128, autor em 26 `#9FB0BA`, barra 140×4, frase de abertura 54. As três faixas da capa encolhem e viram três quadros (Morph). |
| **Cena** | À esquerda: marcador da jornada (o ponto de agora em ciano), ano 78, título 58, texto 31 e, se houver, a caixa "A ferramenta que ficou". À direita: foto de ponta a ponta (860 px). Entre fotos, 6 px **em escuro**, sempre: no fundo claro a divisão vira uma linha branca. Rodapé com número e fonte em 18. Fundo claro; escuro só na cena de abertura ("começo pelo meio"). |
| **Marcador da jornada** | Pontos ligados por fio; o de agora tem 18 px e é ciano; os feitos, 11 px em `INK` (`#C9D4DA` no escuro); os futuros, `#C5D0D7` (`#3A4A55` no escuro). O rótulo é o capítulo em palavras simples, nunca o nome técnico do arco do herói. |
| **A ferramenta que ficou** | Caixa `CL` com filete ciano de 4 px à esquerda, rótulo `CD` e frase Montserrat 30/600. |
| **Virada** | Fundo escuro, sem foto: marcador, frase de abertura 54, frase forte 78, apoio 30 em `#9FB0BA`, barra 140×4. |
| **Virada com foto** | A foto do slide anterior abre na tela inteira, escurecida da esquerda (95%) para a direita (50%), atrás do texto da virada. Número 20 em `#7F919D`, à direita. |
| **Virada com quadro** | A foto em pé abre num quadro da altura da tela, à direita; frase forte 72; legenda sobre foto 20. Número 20 em `#7F919D`, à esquerda. O escurecimento da borda começa 4 px antes da foto e usa a mesma curva longa das partes. |
| **Abertura de parte** | Fundo escuro: "Parte N de M", título 96, barra 120×5, apoio 34 em `#9FB0BA`; à direita, a foto da fase em tom marinho (720 px). A borda esquerda some numa **máscara da própria foto**, não num degradê por cima: numa camada só não sobra fio claro na divisão. A curva esconde os primeiros 15% da foto e deixa o rosto claro. Número 20 em `#7F919D`, à direita (56 px da borda, 40 px de baixo). |
| **Slide de informação** | Moldura do `closerbase`: cabeçalho de 86 px com faixa ciano de 6 px embaixo; conteúdo com margens de 96 px; rodapé escuro de 84 px com a fonte e a logo. Rótulo + título (52 ou 48) e um visual dominante. |
| **Cartão** | Branco, contorno de 1 px `#DCE3E8` sem desfoque (`SOMBRA`), filete de 4 px em cima ou à esquerda (`INK`; `C` no destaque). O cartão de destaque é escuro, com filete ciano. |
| **Slide que junta dois assuntos** | Ao reduzir um deck, junte só pares que contam a mesma coisa: duas fotos em pé lado a lado, um número numa caixa escura ao lado do texto. Nunca junte o que emociona. |
| **Dado** | Quadrados e barras em `#9FB3BF`; o que está em destaque, em `C`. Sempre com a frase "Cada quadrado é...". |
| **Recado** | Filete ciano de 4 px à esquerda, texto 27 em `INK`, parado na tela (sem clique). |
| **Fecho** | Fundo escuro: linha 1 em 64/500 `#9FB0BA`; a frase forte em 120/700, com a parte que pesa em ciano; barra 140×4; linha 3 em 48/600; "Obrigado. Perguntas?" 36/500 `#7F919D`. A frase forte responde ao título da capa. |

## 5. Superfícies, filetes e barras

- **Filete de destaque:** 4 px (cartões, caixas, recado). **Divisória de lista:** 1 px `LINE` (no escuro, `#2A3944`). O 6 px só existe na moldura (a faixa ciano do cabeçalho) e na faixa do topo da foto do "hoje", na capa.
- **Barra de título:** 120×5 embaixo de título (capa e parte); 140×4 embaixo de frase (epígrafe, viradas e fecho).
- **Sem sombra borrada** (vira bloco cinza no PDF), sem vidro, sem cantos arredondados (o círculo do marcador e os nós de organograma são as exceções).
- **Margem esquerda por componente:** 96 px na moldura, nas viradas e no fecho; 110 nas cenas; 120 na capa e nas partes.

## 6. Fotos

- **O rosto do palestrante aparece.** Nunca foto de máscara, nunca uma em que ele mal aparece. Enquadrar no rosto (`foco` e `zoom`).
- **Borrar** telas com dados, valores e marcas de terceiros (adesivo, monitor, papel com número).
- **Retoque:** batente, janela ou pilar claro atrás da cabeça, perto da borda que escurece, vira "uma linha branca" na divisão. Resolva com outro foco ou com o parâmetro `remendo`.
- **Tom marinho** (`#0B141A`, `#2E5262`, `#E4EFF3`) só no passado: as faixas do passado na capa, os quadros da epígrafe e as fotos das partes.
- **Morph:** o mesmo nome de foto nunca muda de foco entre slides (o `morph.py` confere). O objeto que viaja não leva `data-r`.
- **Lista de fotos:** registre aqui quais fotos ficam fora da palestra e onde cada uma pode entrar, para ninguém recolocar uma foto recusada.

## 7. Movimento

**O pedido que deu origem ao padrão:** "o máximo de tecnologia e movimento, sem perder a essência ou atrapalhar a apresentação".

**As três regras cobradas depois da primeira versão:**
1. **A troca de slide não pisca.** O slide novo aparece por cima do anterior, que fica inteiro embaixo, sem deslize lateral.
   - O defeito antigo: os dois slides ficavam semitransparentes ao mesmo tempo, e o fundo claro aparecia no meio da troca ("desconfortável ao olho").
2. **Nenhum efeito vem depois do texto.** Tudo começa junto com o slide, aos 0,12 s, o mesmo instante da entrada normal.
   - Nada de "entra depois", nada de itens um por vez, nada de linha esperando a outra. O contrário foi chamado de "horrível".
3. **Diagrama se move em blocos.** Num organograma, cada empresa é um bloco (círculo, nome, responsável e as suas áreas). Todos saem juntos do centro.
   - A receita automática `centro` do motor separa as peças e fica "desincronizada".

**O que existe:**
- **Morph (900 ms):** poucas passagens, só onde o mesmo objeto conta a história (na palestra original foram quatro: capa → epígrafe; uma cena → a virada com a mesma foto; um mosaico → a virada com quadro; e uma no fim).
- **Movimento da palestra:** em `motor/movimento.py`, aplicado por `poe_movimento` depois do save. A curva é `cubic-bezier(.16,1,.3,1)`. Todos os movimentos começam aos 0,12 s:

| Movimento | Onde | Duração |
|---|---|---|
| Foto que se aproxima e para (`mv-respira`, de 1,09 para 1) | Fotos de ponta a ponta das cenas e das partes. Nunca nas fotos do Morph | 8 s |
| Frase que sai do desfoque (`mv-nitida`) | Título da capa e das partes, frase forte das viradas, a epígrafe e o fecho (`mv-lenta`) | 1,1 s (1,6 s no fecho) |
| Barra que se desenha (`mv-barra`) | Barras de título | 1 s |
| Foto da parte entra pela direita (`mv-entra-dir`) | Aberturas de parte | 1,2 s |
| Ponto da jornada acende (`mv-ponto`) e solta um anel | Marcador de cenas e viradas | 0,8 s; anel de 1,6 s a partir de 0,3 s |
| Quadrados que varrem (`data-varre`) e números que contam (`data-conta`) | Slides de dado | 1,5 s e 1,4 s |
| Barras que sobem juntas (`data-anima="cresce"`) | Gráfico de barras | 1,3 s |
| Organograma em blocos (`org-hub`, `org-un`, `org-linhas`) | Organograma | 1 a 1,2 s |

- **Até 2 animações por slide.** O recado fica parado.
- **Saída do slide:** o slide que sai mantém as animações até sumir. Nada salta para o fim no meio da troca.
- **Link aberto direto num slide do meio:** a capa some na hora.
- **Estado final:** é idêntico ao da versão sem movimento, conferido foto a foto em `?static=1`. Com "reduzir movimento", em `?static=1` e no PDF, nada anima.
- **Como conferir um instante:** num navegador de verdade, servindo o deck em localhost (`python3 -m http.server`). Aperte a seta, pause só as animações criadas pela troca e ponha cada uma no `currentTime` desejado.
  - O Chrome sem janela não serve para isso: nele, transições e animações não andam com o tempo virtual.
  - A primeira foto tirada depois de pausar pode vir atrasada; tire de novo.

## 8. Regras técnicas

- **Nunca `position:relative` inline no `<section>`** (empurra os slides seguintes para baixo na tela; o PDF não mostra).
- 1920×1080. Se a numeração mudar, o roteiro de bolso precisa ser atualizado junto.
- O HTML fica abaixo de 5 MB (deck mais pesado do que isso já não abriu).
- Conferir na tela: a foto de cada slide, não só o PDF.

## 9. O que a revisão nunca faz

- Não muda texto, ordem, fotos nem o número de slides.
- Não inventa cor, tamanho nem componente. Se o desvio parecer melhor que o padrão, aponte e pergunte.
- Não tira o Morph nem as fotos de ponta a ponta. Não volta com os círculos padrão na capa.
- Não mexe no `closerbase.py` para resolver um desvio de um deck: a mudança valeria para todos os decks.

## 10. Regras para o script

O `audita_ds.py` lê este bloco. Ao mudar uma regra acima, mude aqui também. Num deck novo, troque `deck` e `slides`.

```json
{
  "deck": "Palestra no padrão VMB",
  "slides": 33,
  "limite_html_mb": 5,
  "cores": ["#F7F9FA", "#FFFFFF", "#16232F", "#33424E", "#6B7A86", "#DCE3E8", "#E3F6FA", "#12B6D3", "#0A8CA3",
            "#111A21", "#C9D4DA", "#9FB0BA", "#7F919D", "#2A3944", "#3A4A55", "#C5D0D7", "#9FB3BF", "#B8C6CF"],
  "sobreposicao_rgb": "17,26,33",
  "familias": ["Montserrat,Inter,sans-serif", "Inter,sans-serif"],
  "pesos": ["500", "600", "700"],
  "filetes_px": [1, 4],
  "filetes_excecao": [{"lado": "border-bottom", "px": 6, "motivo": "faixa ciano do cabeçalho da moldura"}],
  "barras": [[120, 5], [140, 4]],
  "papeis": [
    {"nome": "Título de slide de informação", "tag": "h2", "tem": {"line-height": "1.14"}, "confere": {"font-size": ["52px", "48px"]}},
    {"nome": "Título da cena", "tag": "h2", "tem": {"line-height": "1.12"}, "confere": {"font-size": ["58px"]}},
    {"nome": "Título da parte", "tag": "h2", "tem": {"line-height": "1.02"}, "confere": {"font-size": ["96px"]}},
    {"nome": "Frase forte da virada", "tag": "p", "tem": {"font-weight": "700", "line-height": "1.1", "color": "#FFFFFF"}, "confere": {"font-size": ["78px", "72px"]}},
    {"nome": "Frase de abertura no escuro", "tag": "p", "tem": {"font-weight": "500", "color": "#C9D4DA"}, "confere": {"font-size": ["54px", "36px"]}},
    {"nome": "Texto da cena", "tag": "p", "tem": {"line-height": "1.42"}, "confere": {"font-size": ["31px", "30px"]}},
    {"nome": "Legenda sobre foto", "tag": "span", "tem": {"position": "absolute", "color": "#FFFFFF", "line-height": "1.3"}, "confere": {"font-size": ["20px"]}},
    {"nome": "Número do slide no escuro", "tag": "span", "tem": {"position": "absolute", "bottom": "40px", "font-size": "20px"}, "confere": {"color": ["#7F919D"], "right": ["56px"]}}
  ]
}
```
