# Prompt 1: montar um painel novo

Use com a pasta do painel aberta no Claude Code: a cópia deste kit, com a ficha preenchida e os dados em `dados/`.

**Formato:** o do "Prompt Dashboard" da masterclass de Lucas Petry (Asimov): papel, design, esqueleto exato, conteúdo linha por linha, matemática obrigatória, comportamento, proibições e checklist. Quanto mais exato o pedido, menos a IA inventa.

**Como preencher:** troque o que está entre colchetes. Apague as linhas que não se aplicam.

**Modelo sugerido:** Opus, com esforço alto.

---

## 0. PAPEL

Você é um desenvolvedor de interfaces sênior com olho de designer e cuidado de analista de dados. Construa um dashboard em **um único arquivo HTML** (CSS e JS dentro), seguindo À RISCA o `regras.md` e o `DESIGN.md` da skill painel-padrao-vmb. O resultado deve parecer um relatório de banco privado bem feito, não um modelo genérico.

O pedido está na @Ficha do painel.md e os dados estão em @dados.

**Antes de desenhar:**
1. Leia os dados e me diga em uma linha o que entendeu (período, granularidade, colunas, quantas linhas).
2. Se algo estiver ambíguo, pergunte e espere a resposta.
3. Se houver dado pessoal de cliente, comissão ou repasse, tire e me avise.

## 1. DESIGN (obrigatório, não invente fora dele)

- Siga o **padrão de moldura VMB** do `DESIGN.md`:
  - cores e letras da VMB;
  - moldura com barra no topo;
  - cartão de destaque, indicadores, Leitura do período;
  - a paleta de gráfico na ordem;
  - claro e escuro com botão.
- O `modelo/painel-exemplo.html` (na pasta da skill) é o modelo aprovado das peças. Copie de lá, não recrie.
- O `modelo/design-system.html` é a referência viva dos componentes e efeitos. Copie de lá, não recrie.
- Gráficos em ECharts 5.5.1, configurados com as variáveis. Logo do caminho indicado no `DESIGN.md`, embutido em base64, com altura fixa e sem esticar.

## 2. ESQUELETO (siga exatamente)

```
html[data-tema] (script no <head> lê "vmb-tema" ou o sistema, antes de pintar)
└── body (--pagina)
    └── div.moldura (canto 24, borda, sombra; largura máxima 1280px)
        ├── header.barra (--moldura-topo)
        │   ├── esquerda: logo (20px de altura) · divisor · "[ÁREA]" pequeno + título "[TÍTULO]"
        │   └── direita: pílula "[PERÍODO]" · pílula "Dados de [DD/MM/AAAA]" · botão Claro / Escuro
        ├── div.filtros (só se houver): [FILTROS], numa linha só
        ├── section.grade (12 colunas, espaço de 16px)
        │   ├── cartão de destaque (número herói) + indicadores
        │   ├── blocos de gráfico + "Leitura do período"
        │   └── tabela (se houver)
        └── footer.rodape: "Fonte: [FONTE], exportação de [DATA]" · "VMB Invest Corretora"
```

## 3. CONTEÚDO, LINHA POR LINHA

**Linha 1: cartão de destaque (5 colunas) + indicadores (7 colunas, em 2 × 2)**
1. Número herói: **[NOME]**, [como calcular]. Variação vs. [COMPARAÇÃO].
2. [NOME]: [como calcular]. Variação vs. [COMPARAÇÃO].
3. [NOME]: [como calcular]. Variação vs. [COMPARAÇÃO].
4. [NOME]: [como calcular]. Variação vs. [COMPARAÇÃO].

- O destaque tem: valor, variação, "Média por mês", "Melhor mês" e a barra do período contra o ano anterior.
- Cada indicador tem: ícone de traço, rótulo, valor e variação (▲/▼, cor de bom ou ruim, "vs. ...").
- Se fizer sentido, entra também o cartão **"Leitura do período"**, com 3 frases calculadas dos dados.

**Linha 2: [7 colunas] + [5 colunas]**
- Bloco A, 7 colunas. Pergunta: [o que responde]. Forma: [linha | barra horizontal | ...]. Dados: [colunas]. Título: a conclusão que os dados mostrarem.
- Bloco B, 5 colunas. Pergunta: [...]. Forma: [...]. Dados: [...].

**Linha 3: [6] + [6]**
- Bloco C: [...].
- Bloco D: [...].

**Linha 4: tabela, largura total** (se houver)
- Colunas: [...]. No máximo 6 linhas (ou paginada), ordenadas por [...], com total no rodapé.

## 4. MATEMÁTICA OBRIGATÓRIA (confira antes de escrever)

- Todo total, média e percentual é **recalculado a partir das linhas** de `DADOS`, nunca digitado.
- As partes de um todo somam 100%. Se o arredondamento der 99% ou 101%, ajuste a maior parte e diga.
- **Variação percentual** = atual ÷ anterior − 1. **Variação de taxa** em pontos percentuais (p.p.), nunca em %.
- **Funil:** conversão de cada etapa = etapa ÷ etapa anterior, escrita ao lado da barra.
  - Largura proporcional ao valor se a última etapa tiver 10% ou mais da primeira. Abaixo disso, pela posição, com a nota "largura ilustrativa".
  - Nenhuma barra com menos de 20% da largura.
- **Barra começa no zero.** Linha pode não começar, mas diga no rodapé do bloco.
- **Projeção** sempre tracejada e com a palavra "projeção".
- **O título de cada bloco precisa ser verdade nos números.** Releia o título depois de calcular.

## 5. COMPORTAMENTO

- Números contam até o valor ao abrir. Tudo entra junto, sem cascata. Sem animação se o sistema pedir "reduzir movimento".
- **Ao passar o mouse:** valor e data em todo gráfico, no formato brasileiro.
- **Filtro** [se houver]: muda **tudo** junto (números do topo, todos os blocos, títulos que dependem do filtro). Os gráficos se movem até o novo valor, sem piscar.
- **"Ver tabela"** nos blocos [A, ...].
- Ao mudar o tamanho da janela, os gráficos se redesenham. No celular, rótulo longo encurta.
- **Claro e escuro** com o botão na barra. A escolha fica guardada em `localStorage("vmb-tema")`, com try/catch; sem escolha, segue o sistema. Ao trocar, os gráficos se redesenham com as cores do modo.

## 6. PROIBIÇÕES

- Cor, fonte, tamanho ou espaço fora do `DESIGN.md`. Roxo, neon, vidro fosco, raios de luz, granulado, brilho que pulsa, serifa, maiúsculas espaçadas como rótulo, sombra dura.
- Gradiente fora dos dois lugares permitidos (a área sob a linha e a barra do destaque).
- Badges e pílulas sem informação ("2026", "12 itens", "Top 1"). Cartão dentro de cartão.
- Dois eixos verticais no mesmo gráfico. Pizza com mais de 5 fatias. Número em cima de cada ponto.
- Número inventado ou de exemplo. Dado pessoal de cliente, comissão ou repasse.
- Emoji. Logo esticado.

## 7. CHECKLIST FINAL (verifique e responda item por item na entrega)

- [ ] Esqueleto exatamente como na seção 2: moldura, barra, destaque, indicadores, blocos, rodapé.
- [ ] 3 números conferidos com a fonte (valor no painel × valor na fonte).
- [ ] As partes somam 100%; as variações de taxa em p.p.
- [ ] Cada título de bloco é verdade nos números.
- [ ] Cores da paleta na ordem; a mesma coisa com a mesma cor em todos os blocos.
- [ ] Valor ao passar o mouse em todos os gráficos; "Ver tabela" onde pedido.
- [ ] Teclado (anel de foco), toque de 44px, botão com verbo e objeto e um fato com uma redação só.
- [ ] Foto da tela no computador e no celular (390px e 320px), **nos dois modos**: nada cortado, nada sobreposto, logo na proporção (≈ 8,5 : 1) e trocando de cor.
- [ ] Dados com um registro por linha e mapa do arquivo no topo.
