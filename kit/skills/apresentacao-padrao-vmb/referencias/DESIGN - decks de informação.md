# Design system · decks de informação da Corretora

A régua dos decks de informação da Corretora (estudos de produto, cartilhas em slides, resumos de DPS, a declaração pessoal de saúde, comparativos) feitos com o `closerbase.py`. Escrita em 14/11/2026, quando os padrões de apresentação e de painel foram levados para os decks de estudo.

Parte do Design System da Corretora, da versão sóbria do `closerbase.py` (03/10/2026) e do padrão de apresentação da VMB (14/11/2026). A palestra com fotos tem régua própria (`DESIGN - palestra com fotos.md`); esta vale para os decks sem foto e sem história.

## 1. Fontes da verdade, em ordem

1. **Este arquivo.** Se o código e este arquivo discordarem, vale este arquivo. Mudança pedida depois pelo dono do deck entra aqui primeiro.
2. **A versão sóbria do `closerbase.py`** (a partir da linha "versão sóbria (03/10/2026)"). Quando uma função aparece duas vezes, vale a **última** definição.
3. **O gerador do deck** (o `build_<nome>.py` de cada deck).
4. **O HTML gerado.**

**Ignore na revisão:** a barra de botões (HUD), as notas do apresentador e o CSS de impressão.

## 2. Cores

- **Base:** fundo `#F7F9FA`, cartão `#FFFFFF`, tinta `#16232F`, texto `#33424E`, apoio `#6B7A86`, linha `#DCE3E8`.
- **Marca:** ciano `#12B6D3` (filetes, barras, destaque grande), ciano escuro `#0A8CA3` (destaque de texto no claro, rótulos), ciano claro `#E3F6FA` (fundo de caixa), escuro `#111A21` (seção, capa, cartão de destaque).
- **No escuro:** branco, `#C9D4DA` (texto), `#9FB0BA` (apoio), `#7F919D` (discreto), `#2A3944` (linha).
- **Dado:** neutro `#9FB3BF`; destaque em ciano. Escala de ciano para tons (`#D5EEF4`, `#C2E7F0`, `#AEDFEB`, `#9AD7E6`, `#86CFE1`, `#7FD3E3`).
- **Semáforo, só em gráfico e tabela de comparação:** âmbar `#F5B940`, verde `#45B87B`, coral `#EE7B6A`. Nunca em texto corrido nem em título. **Nunca a cor sozinha:** verde e coral se confundem para quem tem daltonismo, então cada célula leva também o símbolo ou a palavra (✓, ◐, ✗, "mais exclusões").
  - Variantes do semáforo dentro de tabela (14/11/2026, comparativo de coberturas): âmbar escuro `#A86A00` no símbolo "◐" (o âmbar claro some no fundo branco) e fundo rosado `#FBE9E6` na célula de "mais exclusões".
- **Mapa de preço das tabelas** (comparativo, slides de preço): a escala de ciano vai também a `#A6DFEA`, `#CFEFF5` e `#E8F7FA`, do mais barato ao mais caro.
- **Cor de seguradora:** só nos gráficos de comparação, sempre a mesma cor para a mesma seguradora em todos os slides. Fora do gráfico, a seguradora aparece pelo nome, não pela cor.

## 3. Tipos

- **Montserrat** nos títulos e números grandes; **Inter** no resto.
- **Pesos:** 400, 500, 600 e 700. **Nada de 800** (versão sóbria: "pesos até 700").

| Papel | Fonte | Tamanho | Peso | Cor |
|---|---|---|---|---|
| Rótulo do título (eyebrow) | Inter, caixa alta, 0,16em | 21 | 700 | `#0A8CA3` |
| Título de slide | Montserrat, entrelinha 1,14 | **52**; **48** ou **44** em slide denso (tabela ou gráfico grande) | 700 | tinta, destaque em ciano escuro |
| Texto | Inter | 26 a 30 | 400 | texto |
| Recado (rodapé do conteúdo) | Inter, filete ciano de 4 px à esquerda | 27 | 400 | tinta |
| Rótulo pequeno | Inter, caixa alta, 0,14em | 19 | 700 | apoio ou ciano escuro |
| Tabela | Inter | 20 a 24 (nunca abaixo de 18 na projeção) | 400; cabeçalho 700 | texto |
| Fonte e nota de rodapé | Inter | 18 a 20 | 400 | apoio |

## 4. Componentes

- **Moldura:** cabeçalho de 86 px com faixa ciano de 6 px embaixo; margens de 96 px; rodapé escuro com a fonte e a logo da Corretora (VMB invest | CORRETORA).
- **Um visual dominante por slide** (gráfico, tabela, desenho ou números soltos), poucas palavras, sem cara de apostila.
- **Gráfico concreto:** valor em reais ou "cada quadrado é um cliente". Porcentagem e janela móvel não funcionam.
- **Tabela:** linhas finas de 1 px `#DCE3E8`, sem fundo listrado colorido; a linha em destaque pode ter fundo `#E3F6FA`.
- **Cartão:** branco, contorno de 1 px `#DCE3E8`, filete de 4 px (tinta; ciano no destaque). Sem sombra borrada, sem vidro, sem canto arredondado (pílula de rótulo e círculo de passo são as exceções).
- **Ícones:** de traço (`icones.py`), nunca em bola colorida ("infantil").
- **Comissão:** nunca em deck que vai ao time ou ao cliente; só em material marcado como uso interno.
- **Print de portal:** sempre coberto em número de proposta, de simulação, de apólice, CPF, nome e valor de cliente, com a skill `fotos-e-video-vmb` (`cobrir_dados.py`: mosaico forte, preservando o rótulo, e conferência por leitura de texto). Regra de 15/11/2026, depois de um deck em que números de proposta só foram achados na auditoria.

## 5. Movimento (padrão de 14/11/2026)

- **Troca de slide sem piscar:** o slide novo aparece por cima do anterior. Está no `closerbase.py` desde 14/11/2026; deck gerado antes disso precisa ser gerado de novo.
- **Tudo começa junto com o slide.** Nenhum efeito depois de texto já presente, nada entrando um por vez.
- **Até 2 animações por slide.** Gráfico anima do jeito da história: varre, cresce, abre, destaca. Recado parado.
- O estado final é igual à versão parada (`?static=1`).

## 6. Regras técnicas

- **Nunca `position:relative` inline no `<section>`.**
- 1920×1080. **Até 35 slides de conteúdo** (referências não contam).
- HTML abaixo de **5 MB**.
- Conferir na tela, slide a slide, não só no PDF.

## 7. O que a revisão nunca faz

- Não muda texto, número, ordem nem o número de slides.
- Não inventa cor, tamanho nem componente; se o desvio parecer melhor, aponta e pergunta.
- Não mexe no `closerbase.py` para resolver o desvio de um deck só.

## 8. Regras para o script

```json
{
  "deck": "Decks de informação da Corretora",
  "limite_html_mb": 5,
  "cores": ["#F7F9FA", "#FFFFFF", "#16232F", "#33424E", "#6B7A86", "#DCE3E8", "#E3F6FA", "#12B6D3", "#0A8CA3",
            "#111A21", "#C9D4DA", "#9FB0BA", "#7F919D", "#2A3944", "#9FB3BF", "#B8C6CF", "#AEBCC5",
            "#D5EEF4", "#C2E7F0", "#AEDFEB", "#9AD7E6", "#86CFE1", "#7FD3E3",
            "#F5B940", "#45B87B", "#EE7B6A",
            "#A86A00", "#FBE9E6", "#A6DFEA", "#CFEFF5", "#E8F7FA"],
  "sobreposicao_rgb": "17,26,33",
  "familias": ["Montserrat,Inter,sans-serif", "Inter,sans-serif"],
  "pesos": ["400", "500", "600", "700"],
  "filetes_px": [1, 4],
  "filetes_excecao": [{"lado": "border-bottom", "px": 6, "motivo": "faixa ciano do cabeçalho da moldura"}],
  "barras": [[120, 5], [140, 4]],
  "papeis": [
    {"nome": "Título de slide", "tag": "h2", "tem": {"line-height": "1.14"}, "confere": {"font-size": ["52px", "48px", "44px"]}},
    {"nome": "Recado", "tag": "p", "tem": {"border-left": "4px solid #12B6D3"}, "confere": {"font-size": ["27px"]}}
  ]
}
```
