# DESIGN.md: dashboards da VMB Invest

> **Documento vivo.** Descreve a identidade e a linguagem visual dos painéis, não as funções de um painel específico. É o padrão da VMB, igual para todos: não mude esta cópia (Regra 14 do `regras.md`).

**Padrão atual: a "moldura VMB",** aprovada pelo Thiago em 08/11/2026.

**Exemplo vivo:** `modelo/painel-exemplo.html` (na pasta da skill).

**Catálogo das peças:** `modelo/design-system.html`, com o mesmo CSS do painel (`modelo/vmb-moldura.css`).

**Moldura flutuando,** aprovada pelo Thiago em 08/11/2026, à noite: um fundo suave que se mexe devagar atrás da moldura (seções 4 e 10). Na mesma rodada ele recusou o céu de estrelas atrás ("não precisa colocar o céu atrás").

**Acessibilidade e fundo que assenta,** aprovados pelo Thiago em 19/11/2026 (opção A, entre duas): o fundo vivo chega ao lugar em 4,5s e para; foco do teclado, toque de 44px, nomes para leitor de tela, "um fato, uma redação" e uma escala só de cantos (seções 4, 5, 10, 11 e 12). Vieram da avaliação de uma skill pública de gosto visual (a "taste-skill").

**Histórico do visual (08/11/2026).** "Sora" e "Hanzo" são dois design systems de painel estudados num curso da Asimov; serviram de referência de ideias, nunca de visual. antes da moldura, o Thiago recusou cinco versões. Elas mostram o que **não** fazer:

| Versão | Por que foi recusada |
|---|---|
| A sóbria | "Muito básico" |
| A cópia do Sora | Parecia "um planeta" |
| A VMB futurista | "Muito futurista" |
| A corporativa escura | "Cara de Claude" |
| A mistura Hanzo + Sora | "Frankenstein", "copia e cola" |

O que ele quis: **corporativo, bonito e harmonioso, numa moldura, com as ideias de gráfico e apresentação do Sora, nas cores e letras da VMB, com claro e escuro.**

**Origem das cores e letras:** o Design System da VMB Invest Corretora:
- o `closerbase.py` dos decks (a skill `apresentacao-padrao-vmb` traz uma cópia), que gera o design system dos slides.

---

## 1. Identidade

- **Produto:** painéis de dados da VMB Invest (Corretora, Estratégia e Risco e áreas parceiras).
- **Quem usa:** os sócios, os especialistas, os assessores e o back-office. Gente de negócio, não analista de dados.
- **O padrão:** o painel inteiro fica **dentro de uma moldura única**, corporativa. As ideias de gráfico e de apresentação vêm do Sora (cartão de destaque, indicadores com ícone, área com ponto final, leitura do período), redesenhadas nas cores e letras da VMB.
- **Referência de fora inspira, não se cola.** Nada de copiar o visual de outro site. Cópia literal virou "Frankenstein".

---

## 2. Modos: claro e escuro, com botão

- Todo painel tem os dois modos e um botão **"Claro / Escuro"** na barra da moldura.
- **Sem escolha,** segue o sistema (`prefers-color-scheme`).
- **A escolha fica guardada** em `localStorage("vmb-tema")`, sempre dentro de `try/catch`, porque em janela anônima o acesso pode falhar.
- **O atributo** é `<html data-tema="claro|escuro">`, aplicado por um script no `<head>`, antes de a página pintar, para não piscar.
- **Página do Claude:** se o painel for publicado lá, o CSS também obedece a `:root[data-theme="dark"]` e `:root[data-theme="light"]`, porque é por esse atributo que o botão de tema da página escolhe. Escreva os seletores com os dois atributos.
- **O logo troca junto:** preto no claro, branco no escuro.

---

## 3. Cores (variáveis no `:root`; nunca uma cor solta fora daqui)

| Variável | Claro | Escuro | Uso |
|---|---|---|---|
| `--pagina` | `#E8EDF1`, com luz radial `#F4F7F9` no topo | `#0A1015`, com luz `#111A21` | Fundo atrás da moldura |
| `--moldura` | `#F5F7F9` | `#0F171D` | Corpo da moldura |
| `--moldura-topo` | `#FFFFFF` | `#111A21` | Barra do topo da moldura |
| `--moldura-borda` | `#DCE3E8` | `rgba(255,255,255,.08)` | |
| `--cartao` | `#FFFFFF` | `#16212A` | Cartões e área dos gráficos |
| `--cartao-borda` | `#E3E9ED` | `rgba(255,255,255,.07)` | |
| `--tinta` | `#16232F` | `#FFFFFF` | Títulos e números |
| `--texto-2` | `#33424E` | `#C9D4DA` | Texto corrido |
| `--apagado` | `#5F6E7A` | `#9FB0BA` | Rótulos, eixos, notas. **Ajuste para painel:** o `#6B7A86` do design system dá 4,4:1; este dá 5,3:1 |
| `--grade` | `#EEF2F5` | `rgba(255,255,255,.06)` | Linhas de grade e trilho das barras |
| `--acento` | `#12B6D3` | `#12B6D3` | O ciano da marca, único destaque |
| `--acento-texto` | `#077A8E` | `#4FC9E0` | Acento em letra pequena (5,0:1 e 8,2:1) |
| `--acento-suave` | `#E6F6FA` | `#142E38` | Fundo do ícone, da "Leitura do período", da linha selecionada |
| `--acento-borda` | `#BFE6EF` | `rgba(18,182,211,.30)` | |
| `--brilho` | `rgba(18,182,211,.10)` | `rgba(18,182,211,.12)` | Brilho radial abaixo da barra da moldura |
| `--bom` | `#1E7A49` | `#5BC98F` | Variação boa, sempre com ▲ |
| `--ruim` | `#B3261E` | `#FF8F80` | Variação ruim e "maior perda", sempre com ▼ ou a palavra |

**Todo texto passa de 4,5:1 nos dois modos.**

### Paleta de gráfico (validada em 08/11/2026)

**Por que existe:** as cores de gráfico dos decks (verde e coral) **reprovaram** no teste de daltonismo. Esta é a mesma família de cores, nos tons que passaram nas 5 verificações:
- claro, sobre `#FFFFFF`;
- escuro, sobre `#16212A`, o cartão da moldura.

| Ordem | Cor | Claro | Escuro |
|---|---|---|---|
| 1 | Ciano | `#0A8CA3` | `#0E9AB4` |
| 2 | Coral | `#E0604C` | `#DD6450` |
| 3 | Azul VMB | `#34489A` | `#5A62CC` |
| 4 | Âmbar | `#C2841A` | `#BF8420` |

**Como usar:**
- **Sempre nesta ordem.** A cor segue a coisa: "Vida individual" é ciano em todos os blocos.
- **Barra, linha e área:** até 4 cores. **Dispersão e mapa:** até 3.
- **Série de referência** (ano anterior, meta, média): linha tracejada de 1,5px em `--apagado`, com o nome escrito na ponta.
- **Se a cor do cartão mudar,** valide a paleta de novo (contraste e daltonismo) antes de usar.

**Escala de intensidade** (uma cor, do menos para o mais):
- Claro: `#5CC4D9` → `#1FA9C4` → `#0A8CA3` → `#0B6474`.
- Escuro (mais = mais claro): `#0B7C91` → `#1FA9C4` → `#5CC4D9` → `#A8E3EE`.

**Divergente** (abaixo e acima de uma referência): coral ← cinza → ciano. O meio é sempre cinza.

---

## 4. A moldura

- **Forma:** canto de 24px, borda de 1px `--moldura-borda`.
- **A moldura flutua** (`--flutua-sombra`, sombra em três camadas):
  - claro: `0 2px 4px rgba(17,26,33,.04), 0 24px 48px -16px rgba(17,26,33,.22), 0 70px 120px -50px rgba(17,26,33,.35)`;
  - escuro: `0 0 0 1px rgba(255,255,255,.03), 0 30px 60px -20px rgba(0,0,0,.75), 0 80px 140px -50px rgba(0,0,0,.9)`.
- **Espaço em volta:** 72px em cima e embaixo e 64px dos lados (20px e 12px no celular). Largura máxima de 1240px, para o fundo aparecer em volta.
- **Fundo vivo** atrás da moldura (`.fundo-vivo`, fixo):
  - três manchas redondas, desfocadas em 70px, nas cores da VMB;
  - claro: `--mancha-1` ciano a 34%, `--mancha-2` azul VMB a 22% e `--mancha-3` ciano escuro a 26%;
  - escuro: ciano a 22%, azul a 20% e ciano escuro a 16%;
  - **as manchas chegam ao lugar em 4,5s, todas juntas, e param** (desde 19/11/2026). Regra de acessibilidade WCAG 2.2.2: nada se mexe sozinho por mais de 5s. Antes, derivavam sem parar (26 a 32s), e só "reduzir movimento" parava.
- **Parallax do fundo** (só com o gesto da pessoa, por isso pode continuar): o fundo anda a 18% da rolagem e acompanha o mouse em até 24px na horizontal e 18px na vertical, sempre numa curva que freia. A moldura fica parada, e é isso que dá a sensação de que ela flutua.
- **Nada de céu, estrelas, planeta, raio de luz ou vidro.** O fundo vivo é só cor suave.
- **Brilho:** um radial de `--brilho` logo abaixo da barra do topo.
- **Barra do topo** (`--moldura-topo`), da esquerda para a direita:
  - o logo VMB Invest Corretora "(tamanho pequeno)", **20px de altura**;
  - um divisor;
  - a área de quem pediu, pequena, em `--apagado` (no exemplo, "Estratégia e Risco": **troque**) e, embaixo, o **título do painel** em Montserrat 600, 17px;
  - à direita: a pílula de período, a pílula de data e o botão Claro / Escuro. Sem botão de pausa: o fundo já para sozinho.
- **Rodapé da moldura:** fonte dos dados, data da exportação e "VMB Invest Corretora", em `--apagado`.

**Logo:**
- **Fonte:** `modelo/logos/vmb-invest-corretora-preta.png` e `-branca.png`, na pasta da skill. Embutido em base64.
- **Nunca esticar:** altura fixa, `width: auto`, `align-self: flex-start`. Proporção na tela ≈ 8,5:1.
- As cópias reduzidas do design system ficam borradas. Não use.

---

## 5. Cartões e grade

- **Grade:** 12 colunas com espaço de 16px, dentro da moldura.
- **Cartão:** canto de 16px, borda de 1px `--cartao-borda`, preenchimento de 20 a 22px.
- **Sombra do cartão:**
  - claro: `0 1px 2px rgba(17,26,33,.04), 0 10px 24px -16px rgba(17,26,33,.18)`;
  - escuro: `inset 0 1px 0 rgba(255,255,255,.04), 0 12px 28px -18px rgba(0,0,0,.7)`.
- **Ao passar o mouse:** o cartão sobe 3px, e a sombra cresce em 0,35s, numa curva que freia.
- **Botões e pílulas:** canto de 999px.
- **Um botão só:** a pílula com contorno (`.botao`). O Claro / Escuro é um seletor, não outro estilo de botão.
- **Foco do teclado:** anel de 2px em `--acento-texto`, a 2px do botão, só no teclado (`:focus-visible`). Nunca tirar o contorno sem pôr outro.
- **Toque:** todo botão tem área de toque de 44 × 44px. Quando o desenho é menor, a área cresce por um `::after` invisível, sem mudar o visual.
- **Nome do botão:** verbo e objeto. Na tela, o curto ("Ver tabela", "Claro"); para o leitor de tela, o completo (`aria-label="Ver tabela do P.A. mensal"`, "Usar modo escuro"), que contém o texto da tela. Estado sempre marcado: `aria-pressed` no Claro / Escuro, `aria-expanded` no "Ver tabela".
- **Sem cartão dentro de cartão.**

---

## 6. Letras

- **Títulos e números:** **Montserrat 600**, nunca mais pesado.
  - número do cartão de destaque: 44px (38px no celular);
  - número de indicador: 26px;
  - título de cartão: 15px;
  - resumo grande dentro do funil: 24px.
- **Texto:** **Inter** 400, 500 e 600, de 13 a 14px.
- **Rótulos:** 12 a 13px, em `--apagado`, em **caixa de frase** ("Apólices emitidas"). **Sem maiúsculas espaçadas** como rótulo.
- **Números:** `font-variant-numeric: tabular-nums`, para não "dançarem".
- **Carregar** do Google Fonts: Montserrat 600; Inter 400, 500 e 600.

---

## 7. As peças

| Peça | Como é |
|---|---|
| **Cartão de destaque** (o número herói) | O valor, a variação, "Média por mês" e "Melhor mês". Embaixo, uma barra do período atual contra o ano anterior, com uma marca no valor anterior. A legenda fica em linha, embaixo da barra: uma marquinha ao lado de "2025: R$ X" e "2026: R$ Y" na ponta (rótulo solto embaixo da marca se sobrepõe em cartão estreito) |
| **Indicador** | Ícone de traço num quadrado `--acento-suave` com canto de 10px, o rótulo, o valor e a variação |
| **Leitura do período** | Fundo `--acento-suave` e 3 frases **calculadas dos dados**, nunca escritas à mão. Cada frase precisa ser verdade nos números |
| **Lista com participação** | Nome, valor, % e uma barra fina de participação, na cor da série |
| **Funil** | Barras de 12px em pílula. O passo de conversão escrito entre as etapas e "maior perda" em `--ruim`. A largura segue a regra do funil do `regras.md` |
| **Gráfico de área** | Linha de 2,5px, **reta** entre os pontos. Área em degradê do acento, de um tom só. Ponto final com aro na cor do cartão. Referência tracejada |
| **Empilhado** | Fresta de 1px na cor do cartão entre os segmentos. Legenda em cima |
| **Ver tabela** | Botão em pílula que troca o gráfico pela tabela (no máximo 6 linhas ou paginada, total no rodapé) |

**Gráficos:**
- ECharts 5.5.1, configurado com as variáveis e redesenhado ao trocar o tema e ao mudar o tamanho da janela.
- O balão, ao passar o mouse, aparece em `--cartao` com borda, no formato brasileiro.
- Na linha e na área, a linha vertical acompanha o mouse.

---

## 8. Gradiente: só em dois lugares

Exceção à Regra 17 do `regras.md`. Gradiente, sempre de **um tom só**, só em:
1. a área sob a linha;
2. a barra comparativa do cartão de destaque (série 1 → acento).

Em nenhum outro lugar.

---

## 9. Evitar

- Vidro fosco, raios de luz, granulado, brilho que pulsa, planeta, céu e estrelas.
- Fundo animado chamativo. O único fundo que se mexe é o "fundo vivo" da seção 4: manchas suaves, devagar.
- Neon e roxo.
- Serifa.
- Badges e pílulas que não informam nada ("2026", "12 itens", "Top 1").
- Maiúsculas espaçadas como rótulo.
- Cartão dentro de cartão. Sombra dura.
- Cópia literal de uma referência.
- Emoji como ícone.

---

## 10. Movimento

- **Entrada:** 520ms, numa curva que freia no fim (`cubic-bezier(.2,.7,.3,1)`). Tudo junto, subindo 12px, sem desfoque e sem cascata (regra dos decks desde 01/11/2026).
- **Números:** contam até o valor ao abrir.
- **Barras:** crescem em 1s.
- **Ao trocar filtro ou tema,** os gráficos se movem até o novo valor e nunca piscam.
- **Fundo vivo e parallax** (seção 4): as manchas assentam em 4,5s e param; depois, o fundo só anda com o mouse e a rolagem, mais devagar que a página.
  - **Regra dos 5 segundos (WCAG 2.2.2):** nada se mexe sozinho por mais de 5s. Se um dia algo precisar se mexer sem parar, ganha um botão de pausa (foi a opção B, recusada em 19/11).
  - **Por quê:** é a lição do curso "Criando Sites Imersivos em 3D", da Asimov. Profundidade vem de camadas em ritmos diferentes, não de muita coisa se mexendo.
  - **Sem cascata,** que fica proibida pela regra dos decks.
- **Respeite "reduzir movimento"** (`prefers-reduced-motion`): sem animação de entrada, sem deriva, sem parallax e sem o cartão subindo.

---

## 11. Celular (até 640px)

- A barra da moldura quebra em duas linhas, e a parte da direita (data e Claro / Escuro) também quebra se faltar espaço. Até 19/11/2026, o botão Escuro saía cortado em 320px. A pílula de período já some a partir de 1100px de largura, e o título do painel pode quebrar linha a partir daí (em 800px ele saía com reticências).
- Conferir em 390px **e em 320px** (o celular mais estreito).
- Tudo em uma coluna.
- Indicadores em 2 colunas até 420px e em 1 coluna abaixo disso.
- Rótulo longo de gráfico encurta. Nada vaza para os lados.

---

## 12. Disciplina de uso

- Sempre as variáveis desta página, nunca cor, tamanho ou espaço solto.
- **Cantos, uma escala só:** `--r-moldura` 24px, `--r-cartao` 16px, `--r-peq` 10px (ícone, balão do gráfico, amostra de cor) e `--r-pilula` 999px. A moldura no celular usa 16px. As marcas do gráfico (barra, quadradinho da legenda) ficam fora da escala.
- **Um fato, uma redação:** o mesmo número ou período escrito igual em todo o painel. Comparação: "vs. jan a out de 2025"; período: "jan a out de 2026"; a mesma frase no indicador e no funil ("de cada 10 clientes com R1, 2 fecharam").
- Estilo em classes e variáveis no `<style>`, não espalhado em `style=""`.
- Um componente reaproveitado (o mesmo indicador, o mesmo cartão) em vez de várias versões parecidas. As peças estão no catálogo `modelo/design-system.html`.
- Ícones de traço (como os 28 do design system da Corretora), nunca cheios nem coloridos.
- A Sucessão Patrimonial tem identidade própria. Painel de sucessão não usa esta página sem a Estratégia e Risco pedir.
