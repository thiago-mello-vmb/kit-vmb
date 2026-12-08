# O relatório

Base: o curso "Montando seu primeiro relatório profissional em dados" e o "Modelo de relatório.pdf" da Asimov (detalhe em `curso/estatistica-e-relatorio.md`, seção 3), mais o que aprovamos na Estratégia e Risco da VMB.

## Princípio: conclusão primeiro, método por último

Quem lê só o primeiro bloco precisa sair com a resposta. O detalhe técnico fica no fim, para quem quiser conferir.

**As 5 seções do curso de relatório (10/11/2026):** resumo executivo, achados, implicações, ações e detalhamento técnico. Na moldura VMB elas ficam como abaixo. **O resumo se escreve por último,** depois dos achados e das implicações, e só depois de passar pela conferência em 6 itens (`conferencia()`, em `rotina-e-conferencia.md`).

## Estrutura

1. **Cabeçalho:** título que diz o tema, a data, a fonte dos dados (sistema, exportação de dd/mm/aaaa) e o período coberto.
2. **Resumo**, em três blocos curtos:
   - *O que encontramos:* de 1 a 3 frases com o achado central e o número principal.
   - *Por que importa:* a consequência para o negócio.
   - *O que fazer,* em dois prazos (`acoes={"curto": [...], "medio": [...]}`):
     - "Agora" e "Nos próximos meses";
     - cada ação começa por verbo e tem um limiar tirado do próprio dado, como o 3º quartil ("rever o funil dos assessores abaixo de 25% de conversão, o quartil de baixo").
3. **Números de destaque:** um número herói (`cartao_destaque`) e de 2 a 4 indicadores (`cartao`), cada um com o número, o rótulo e a comparação ("R$ 1,8 mi · prêmio de jan a out · ▲ 22% sobre o mesmo período do ano passado", números inventados).
4. **Achados:** um bloco por pergunta respondida.
   - O título é a conclusão. Por exemplo: "Dezembro vende o dobro de um mês médio", e não "Sazonalidade".
   - Logo abaixo, 2 ou 3 linhas com os números, o n de cada grupo e a comparação justa (mesmo período).
   - Um gráfico por achado, o que sustenta a conclusão.
   - Linguagem de associação: "anda junto", "tende a", "sugere".
5. **Projeção,** quando houver:
   - o gráfico com faixa;
   - a frase "deve fechar entre X e Y";
   - o modelo e o erro no teste;
   - as premissas.
6. **Implicações** (`implicacoes=[...]`, o cartão "O que isso significa", depois dos achados): o que o achado quer dizer para a decisão e **quais outras explicações** caberiam (mais exposição, regra que mudou, contrato grande, troca de apólice contada como venda nova). Fato, implicação e ação ficam separados.
7. **Cuidados:** o que os dados não permitem afirmar. Por exemplo: base pequena, mês incompleto, mudança de regra, correlação que não prova causa, métrica que não é faturamento.
8. **Como foi feito:** fonte, filtros com o funil (o que ficou de fora e quantas linhas), definições das métricas, testes usados e por quê. Linguagem curta, mas com o que outro analista precisa para replicar.
   - **Estatística:** na ordem pressuposto, motivo, teste e resultado, com o n de cada grupo. Use a frase-padrão de `rotina-e-conferencia.md`, seção 7.
   - **População inteira:** não há teste; diga isso.

**Excel junto:** quando quem lê vai mexer nos números, grave as tabelas com `salvar_excel()`. Use arquivo novo, com a data no nome; o que sai do Mac leva só agregados.

## Regras de texto

- Português simples, frases curtas, sem jargão no corpo. O teste estatístico fica no item 8.
- Números no padrão brasileiro, com unidade: `R$ 1,2 mi`, `12%`, `+8 p.p.`. Em percentual, dê também a diferença absoluta.
- Separe o fato (achado), o que ele significa (implicação) e o que fazer (ação).
- Nenhum nome de cliente. Nome de assessor só se o público puder ver; no material para os assessores, prefira as posições.
- Sem remuneração de ninguém (regra 2 do SKILL.md).
- O sistema da Corretora se chama "Sistema VMB".

## Formato: o padrão "moldura VMB" (desde 08/11/2026)

O relatório usa o mesmo visual do painel padrão da VMB (skill `painel-padrao-vmb`): a moldura, as cores e letras da VMB, o logo e o botão **Claro / Escuro**.

**HTML de arquivo único** (`templates/relatorio.html`, montado por `montar_relatorio()`), com logo e gráficos embutidos. Abre em qualquer navegador, vai por WhatsApp e e-mail e imprime em PDF.

| Parte da moldura | O que vai | Parâmetro |
|---|---|---|
| Barra do topo | Logo, a área de quem pediu (sem ela, "VMB Invest"), o título, as pílulas de período e de data, o botão Claro / Escuro | `titulo`, `area`, `periodo`, `data_dados` |
| 1ª linha | O **número herói** à esquerda e os indicadores (2 colunas) à direita. Sem herói, os indicadores ocupam a linha | `destaque=cartao_destaque(...)`, `cartoes=[cartao(...)]` |
| 2ª linha | "O que encontramos" e "Por que importa" (7/12) e "O que fazer" no cartão ciano (5/12) | `encontramos`, `importa`, `acoes` |
| Achados | Com gráfico: cartão inteiro, texto à esquerda e gráfico à direita. Sem gráfico: meio cartão, em pares | `achados=[achado(...)]` |
| Projeção | Um achado com o gráfico da projeção | `projecao=achado(...)` |
| Implicações | O cartão "O que isso significa", largura inteira | `implicacoes=[...]` |
| Fim | "Cuidados ao ler" e "Como foi feito" | `cuidados`, `metodo` |
| Rodapé | A fonte dos dados à esquerda; a data, "VMB Invest" e a área à direita | `subtitulo`, `rodape` |

**As peças:**
- `cartao_destaque(numero, rotulo, variacao=, comparacao=, mini=[(rótulo, valor)], barra=dict(atual=, referencia=, titulo=, rotulo_atual=, rotulo_referencia=))`: o número grande, a variação (▲ verde / ▼ vermelho), até 2 números menores e a barra do atual com uma marca na referência (meta ou ano anterior).
- `cartao(numero, rotulo, comparacao, variacao=, icone=)`: o indicador com ícone de traço. A `variacao` é uma fração (0,15 = ▲ 15%) ou um texto ("+3,2 p.p."). Use `inverter=True` quando cair é bom (cancelamento). Sem `icone`, ele é escolhido pelo rótulo.
- `achado(titulo, texto, grafico, legenda, tabela)`: o título diz a conclusão; a `legenda` vira a nota do cartão e diz o que o gráfico mostra.
- Os números contam até o valor ao abrir e a barra do herói cresce em 1s, como no painel. Com "reduzir movimento", nada se mexe.

**Gráficos nos dois modos:** gere cada gráfico com `dois_temas(lambda f: grafico_x(..., "", f), o("NN.png"))`. Ele grava `NN.png` (claro) e `NN-escuro.png`, e o relatório troca junto com o botão. No relatório, o gráfico vai **sem título** (o cartão já tem). Gráfico feito à mão usa `cor("serie-1")`, `cor("apagado")` etc., para sair certo nos dois modos.

**Confira na tela:**
- `bash ~/.claude/skills/analise-de-dados-vmb/scripts/print_relatorio.sh relatorio.html` (1440 px, claro), depois `... relatorio.html 1440 3600 escuro` e `... relatorio.html 500 6400` (estreito);
- confira cortes, números, o logo sem esticar, os gráficos trocando no escuro, a tabela rolando dentro da caixa e nada passando da borda;
- o print sai sem animação e no modo pedido, seja qual for o modo do Mac;
- o painel do navegador do app não fotografa arquivo local, por isso o print vem pelo script, que usa o Chrome invisível.

**Publicar (Artifact)** só quando a pessoa quiser compartilhar, e só com números agregados. Ofereça em uma linha.
- O template já segue as regras das páginas publicadas: sem `<html>`/`<head>`, margem lateral segura e modo escuro que obedece ao botão de tema da página. Publique o mesmo `relatorio.html`, com `nome_pagina` curto (2 a 4 palavras) em `montar_relatorio()` e `icon: "chart"`.
- Antes de publicar, o `quickstart` do Artifact sugere o tipo Dashboard. Ele é para painel recorrente; para relatório de análise, publique a página simples.
- A página nasce privada: só quem publicou abre o link, até compartilhar pelo menu Share.

**Limite conhecido:** os gráficos são imagens; no celular, as letras do gráfico ficam pequenas. Para um painel que o time vai abrir no celular todo mês, use a skill `painel-padrao-vmb` (gráficos que se redesenham no tamanho da tela).

Se a pessoa pedir apresentação ou slides, use o mesmo conteúdo, com um achado por slide (skill `apresentacao-padrao-vmb`).

## Resposta no chat

Depois de entregar:
- de 3 a 5 conclusões em tópicos curtos, com o número principal de cada uma;
- o caminho do relatório, como link de arquivo;
- 1 ou 2 próximas perguntas que valeriam a pena ("quer que eu veja por que a Seguradora 3 cresceu tanto?").
