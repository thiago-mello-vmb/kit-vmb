# Gráficos: claros primeiro, bonitos sempre

Base: a parte de gráficos do curso da Asimov de análise de dados com Claude Code, adaptada para a VMB. Um gráfico existe para tornar uma resposta óbvia. Se o leitor precisa se esforçar, o gráfico falhou.

## 1. O tipo certo para a pergunta

| Pergunta | Gráfico | Função do kit |
|---|---|---|
| Comparar categorias, ranking | Barra horizontal ordenada por valor (não alfabética) | `grafico_barras(serie, titulo, destaque=..., n_rotulo=...)` |
| Evolução no tempo | Linha, com média móvel para tirar o ruído | `grafico_serie(serie, titulo)` |
| Projeção | Linha do realizado + tracejado + faixa sombreada | `grafico_projecao(serie, resultado, titulo)` |
| Relação entre dois números | Dispersão com reta e r no canto | `grafico_dispersao(df, x, y, titulo)` |
| Quais números andam juntos | Mapa de calor da correlação (metade de baixo) | `grafico_heatmap_correlacao(df, colunas)` |
| Distribuição de um valor (P.A., idade) | Histograma; para comparar grupos, boxplot ou violino | seaborn: `sns.histplot`, `sns.boxplot` |
| Dois categóricos × uma métrica | Mapa de calor (ex.: assessor × seguradora) | `sns.heatmap(tabela, annot=True)` |
| Parte do todo | Barra (ou empilhada, com cuidado). **Nunca pizza.** | `grafico_barras(..., formato="pct")` |
| Antes e depois por grupo | Gráfico de inclinação (slope chart) | matplotlib, uma linha por grupo |
| A mesma relação em vários recortes | Pequenos múltiplos (um painel por grupo) | `sns.relplot(..., col=grupo)` |

Gráfico diferente só quando deixa a resposta **mais** clara.

## 2. Menos é mais

- **Ordene** as barras por valor.
- **Um destaque por gráfico:** o destaque na cor 1 (ciano) e o resto em cinza (`cor("neutro")`). `grafico_barras(..., destaque=...)` já faz isso.
- **Acima e abaixo de zero** (variação, sazonalidade): acima em ciano, abaixo em coral. É o divergente do painel padrão.
- **Rótulo direto** (valor na ponta da barra, nome no fim da linha) em vez de legenda e eixo. Em taxas, coloque o n junto ("42%, n=120").
- **Título que diz o achado**, se ele passou pela revisão crítica: "Três produtos fazem 70% do prêmio" é melhor que "Prêmio por produto". **No relatório,** esse título fica no cartão e o gráfico vai sem título (passe `""`); a nota do cartão diz o que o gráfico mostra. Gráfico solto (PNG para WhatsApp) leva o título.
- **Honestidade:**
  - a barra começa no zero;
  - não compare grupos de tamanhos muito diferentes sem normalizar;
  - a escala é a mesma quando dois gráficos são comparados.
- **Sem lixo:** moldura de cima e da direita, grade forte, legenda repetida, 3D, sombra, "badges".
- **Rótulos simples:** "Prêmio anual" e não "premio_anual_total"; "Seguradora" e não "cd_seg". Datas no padrão `jan/26` (o kit já faz).

## 3. Tamanho e legibilidade

- O padrão do kit é 9,6 × 5 polegadas e 150 dpi ao salvar.
- Barra horizontal cresce com o número de categorias.
- Letra: Helvetica Neue (a mais próxima do Inter do painel, que não está instalado no Mac), eixos 11,5 e rótulos 11.
- Texto nunca sobreposto: rótulo longo vai em barra horizontal.
- Mais de 12 categorias: mostre o top 10 e agrupe o resto em "Demais".

## 4. Cores: a paleta do painel padrão (desde 08/11/2026)

`estilo()` usa as cores do painel padrão da VMB (as mesmas da skill `painel-padrao-vmb`), validadas para daltonismo e contraste sobre o cartão de cada modo:

| Ordem | Cor | Claro (cartão #FFFFFF) | Escuro (cartão #16212A) |
|---|---|---|---|
| 1 | Ciano | `#0A8CA3` | `#0E9AB4` |
| 2 | Coral | `#E0604C` | `#DD6450` |
| 3 | Azul VMB | `#34489A` | `#5A62CC` |
| 4 | Âmbar | `#C2841A` | `#BF8420` |

- **Sempre nesta ordem**, e a mesma categoria tem a mesma cor em todos os gráficos do relatório: a cor segue a coisa.
- Neutro (o que não é destaque): `#BAC4CC` no claro e `#4A5966` no escuro. Texto e eixos em `cor("apagado")`.
- Barra, linha e área: até 4 cores. Dispersão e mapa: até 3.
- Projeção: a mesma cor do realizado, tracejada, com a faixa sombreada. É a mesma métrica.
- Mapa de calor: coral (negativo) ← cinza → ciano (positivo).
- **Dois modos:** `dois_temas(desenhar, arquivo)` grava o claro e o `-escuro`; `estilo("escuro")` muda o modo à mão. Fundo do gráfico = cor do cartão, sem moldura nem traços nos eixos, grade fina.
- Fora do padrão VMB (raro), passe outra paleta com `estilo(paleta=[...])`.

## 5. Salvar e conferir

- Salve em `saidas/NN_assunto.png`, numerado na ordem do relatório (com `dois_temas`, sai também o `NN_assunto-escuro.png`).
- **Abra o PNG** (Read) e confira antes de usar:
  - texto cortado ou sobreposto;
  - rótulos legíveis;
  - destaque no lugar certo;
  - números batendo com a tabela.
