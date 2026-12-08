# Regras dos painéis (dashboards) da VMB Invest

Regras para todo painel (dashboard) que o Claude montar para alguém da VMB Invest. O padrão foi aprovado na Estratégia e Risco (Thiago Dias) em novembro de 2026.

O formato padrão é um **arquivo HTML único**: HTML, CSS, JS e dados, tudo dentro. Ele abre com dois cliques, sem servidor, e vai inteiro por WhatsApp, e-mail ou como página do Claude.

Base:
- o método da Asimov Academy (projeto CraqueView, de Cássio Bettim, e curso "Seu Primeiro Dashboard com IA", de Juliano Faccioni);
- as regras da VMB.

A identidade visual está no `DESIGN.md` (nesta mesma pasta `references/`). Siga-o à risca.

---

## Parte 1. Antes de montar

### Regra 1. A ficha vem primeiro

Todo painel começa pela `Ficha do painel.md` preenchida. Se ela não existir, pergunte a quem pediu, numa mensagem só:

1. Para quem é o painel.
2. Qual decisão sai dele.
3. Qual é o **número herói**: a resposta principal, que fica grande no topo. É **um só**.
4. De onde vêm os dados e de quando são.
5. De quanto em quanto tempo ele muda.

Painel sem decisão vira depósito de números. **Mostre só o que ajuda a decidir.** O resto fica de fora ou vai para a tabela no fim.

### Regra 2. Ler os dados antes de desenhar

- **Uma linha de resumo:** diga a quem pediu o que entendeu (período, granularidade, colunas, quantas linhas).
- **Se algo estiver ambíguo,** como qual coluna é a receita, se o valor é mensal ou anual, ou se tem linha de total misturada, **pergunte antes de gerar**.
- **Tabela bagunçada** (subtabelas, abas que se referenciam, linhas de total no meio): organize primeiro, com uma linha por registro e uma coluna por atributo. Diga o que mudou.

### Regra 3. Dados sensíveis

- **Nunca** ponha no painel nome, CPF, e-mail, telefone ou qualquer dado pessoal de cliente. Agregue (por mês, produto, seguradora, assessor) ou troque por um código.
- **Comissão e repasse** nunca entram em material de treinamento nem em painel que vá para o time. Só entram em painel interno, se quem pediu escrever isso no chat e o painel não sair do grupo autorizado.
- Se a planilha vier com esses dados, tire-os **antes** de trabalhar e avise o que foi tirado.
- **O dado bruto com cliente fica no Mac de quem pediu,** em `~/Documents/Análises VMB/`. Nunca vai para o Drive compartilhado nem para página do Claude. Só o painel, já agregado e sem dado pessoal, sai de lá.

### Regra 3-B. Referência de fora não refaz a marca

- A fonte da verdade da marca VMB é este padrão (o `DESIGN.md`). Um site ou painel de fora pode inspirar um efeito ou uma peça, nunca redesenhar a marca. Cópia literal de referência virou "Frankenstein".
- Dos sistemas com login (Sistema VMB, Hub e portais de seguradora), só valem os dados exportados ou lidos com a pessoa logada. O Claude nunca digita senha e nunca altera nada lá.

### Regra 3-A. Análise antes do painel

Se a pergunta for "o que os números estão dizendo" (tendência, correlação, projeção, comparação de grupos), rode antes a skill **`analise-de-dados-vmb`**. O painel mostra a conclusão que a análise sustenta, não substitui a análise.

---

## Parte 2. Os números

### Regra 4. Nada inventado

- Bloco sem dado correspondente: adapte para outra leitura real dos dados ou mostre o estado vazio ("Nenhum dado no período").
- **Nunca** preencha com número de exemplo.
- Dado estimado ou projetado aparece **marcado como projeção**, com linha tracejada e a palavra "projeção" no rótulo.

### Regra 5. Os números fecham

- Totais, médias e percentuais são **recalculados a partir das linhas**, nunca copiados de uma célula de total.
- **Conferência obrigatória antes de entregar:** bata pelo menos **3 números do painel** com a fonte (o número herói e mais dois) e liste os três na entrega, com o valor no painel e o valor na fonte.
- Se algum não bater, **não entregue**. Diga o que diverge.

### Regra 6. Formato brasileiro

- **Dinheiro:** R$ 1.234,56. Com pouco espaço, R$ 1,2 mi e R$ 340 mil. Nunca "M" ou "K" em português.
- **Percentual:** 12,3%. Ponto percentual se escreve "p.p.".
- **Data:** 31/12/2026. Mês por extenso abreviado: jan/26.
- **Milhar com ponto,** decimal com vírgula.
- **Variação** sempre com direção e com a comparação escrita: "▲ 18% vs. mesmo período de 2025".

---

## Parte 3. O arquivo (método CraqueView, para gastar menos a cada alteração)

### Regra 7. Dados legíveis

Os dados dentro do HTML ficam com **um registro por linha**, nunca minificados numa linha só. Uma busca devolve a linha inteira; numa linha só, vem o bloco todo.

```js
const DADOS = [
{"mes":"2026-01","produto":"Vida","valor":182000},
{"mes":"2026-02","produto":"Vida","valor":201500},
];
```

### Regra 8. Mapa do arquivo

Logo no começo do `<style>`, um comentário com as faixas de linha de cada seção. Atualize sempre que uma seção grande entrar ou sair.

```
/* MAPA DO ARQUIVO
   1-XXX      CSS (tokens do DESIGN.md no :root)
   XXX-XXX    HTML (cabeçalho, números, blocos, rodapé)
   XXX-XXX    DADOS: não ler à toa (Regra 7)
   XXX-fim    JS: formatação, gráficos, filtros, eventos
*/
```

### Regra 9. Dados separados do desenho

- `DADOS` traz só os números.
- As funções que desenham os gráficos ficam à parte e leem de `DADOS`.
- Para trocar os números, mexa só em `DADOS`.

### Regra 10. Dados primeiro

Cálculo que roda ao abrir a página (fora de função) fica **depois** do bloco de dados. O navegador lê de cima para baixo.

### Regra 11. Busca e conferência enxutas

- Procure pelo nome exato da função ou da seção e leia só aquela faixa, guiado pelo mapa. Releia o arquivo inteiro só na primeira vez de uma sessão.
- Ao conferir uma mudança na página, peça só o dado necessário (um texto, uma contagem), nunca o HTML inteiro.

---

## Parte 4. Como trabalhar com quem pediu

### Regra 12. Em etapas, na ordem

Uma etapa por vez, mostrando o resultado no fim de cada uma:

1. **Esqueleto:** regiões e o que vai em cada uma, sem acabamento.
2. **Gráficos, bloco por bloco.**
3. **Interação:** passar o mouse, clicar, filtrar.
4. **Acabamento.**

Pedido grande e descritivo vale mais que pedido vago: **siga ao pé da letra o que a pessoa descrever.** Se uma ação deve atualizar outras partes (por exemplo, o filtro muda os números do topo), faça tudo se atualizar junto.

### Regra 13. Revisão prévia

Se o pedido tiver **duas alterações pequenas ou menos**, pergunte antes se há mais algum ajuste para a mesma leva. Com três ou mais, ou com a confirmação, siga direto.

### Regra 14. O padrão é da VMB

- Uma mudança visual que a pessoa aprovar ("ficou bom") vale **para o painel dela**. Não mude o `DESIGN.md` da skill: ele é o padrão da casa e é igual para todos.
- Se a mudança parecer boa para todos os painéis, diga isso na entrega, em uma linha, para a pessoa levar à Estratégia e Risco. O padrão muda na fonte e chega a todos na próxima versão do kit.

### Regra 15. Linguagem da VMB

- Português simples, rótulos curtos.
- "Sistema VMB", **nunca "CRM"**. "Especialista" para o time da Estratégia e Risco.
- **Siglas por extenso na primeira vez:** "P.A. (prêmio anual)".
- **Título que diz a conclusão,** quando houver uma ("A conversão da R2 subiu no 2º semestre"), e não só o assunto ("Conversão").
- **Um fato, uma redação** (19/11/2026): o mesmo número, período ou comparação escrito igual em todo o painel. No exemplo, o destaque dizia "janeiro a outubro de 2025" e os indicadores, "jan a out de 2025".
- **Botão com verbo e objeto:** "Ver tabela do P.A. mensal", "Usar modo escuro". Se o texto da tela for curto, o nome completo vai no `aria-label` (`DESIGN.md`, seção 5).

---

## Parte 5. Gráficos

### Regra 16. A forma certa

| O que mostrar | Forma |
|---|---|
| Um número só | **Número solto**, sem gráfico |
| Evolução no tempo | Linha (ou área, se for uma série só) |
| Comparar categorias | Barra **horizontal**, ordenada do maior para o menor |
| Parte de um todo, até 5 partes | Barra empilhada única ou rosca. Mais de 5: barra horizontal |
| Etapas de um processo | Funil, com o valor e a conversão entre etapas escritos ao lado. Ver a regra de largura abaixo |
| Meta | Barra de progresso com o valor e o % da meta escritos |
| Detalhe | Tabela com no máximo 6 linhas e total no rodapé, ou paginada |

**Largura das barras do funil** (regra de 08/11/2026):

| Quando | Largura |
|---|---|
| A última etapa tem **10% ou mais** da primeira | **Proporcional ao valor** |
| Abaixo de 10% (o funil de 11 etapas do Hub, por exemplo) | **Pela posição** no funil, com a nota "largura ilustrativa" no bloco. Senão as últimas barras somem |

Nos dois casos, **nenhuma barra com menos de 20% da largura**, e o valor real e a % de conversão ficam sempre escritos.

### Regra 17. O que é proibido

- **Gráfico com dois eixos verticais.** Duas medidas de escala diferente viram dois gráficos.
- **Pizza com mais de 5 fatias,** 3D, sombra em gráfico.
- **Gradiente fora dos dois lugares permitidos pelo `DESIGN.md`:** a área sob a linha e a barra do cartão de destaque, sempre de um tom só.
- **Número em cima de cada ponto.** Rotule só o último valor, o maior e o que importa.
- **Linha suavizada.** Linha no tempo passa reta de um ponto ao outro (`smooth: false`), porque a curva inventa uma forma que o dado não tem. No exemplo moderno, a suavização criou uma ondulação entre abril e maio.
- **Cor da série no texto.** Texto usa as cores de texto; a cor da série fica na marca ao lado.
- **Mais de 4 séries no mesmo gráfico.** A partir da 5ª, junte em "Outros" ou faça gráficos pequenos lado a lado.

### Regra 18. O que é obrigatório

- **Cores** da paleta de gráfico do `DESIGN.md`, **sempre na mesma ordem**. A cor segue a coisa, não a posição: se um filtro tirar uma série, as outras não mudam de cor.
- **Legenda** sempre que houver 2 séries ou mais.
- **Ao passar o mouse:** valor e data, em todo gráfico.
- **Linhas de grade** discretas e eixo começando no zero em barra.
- **"Ver tabela"** em cada gráfico importante, para quem precisa do número exato.
- **Fonte e data dos dados** no rodapé do painel: "Fonte: Sistema VMB, exportação de 31/10/2026".

---

## Parte 6. Entrega e publicação

### Regra 19. O que vai junto com o arquivo

Antes do link ou do arquivo, em até 8 linhas:
- o que entrou em cada bloco;
- os 3 números conferidos (Regra 5);
- o que ficou de fora e por quê;
- o que precisa de atenção.

### Regra 20. Onde publicar

- **Arquivo** (WhatsApp, e-mail, reunião): o HTML único, com o logo e as imagens embutidos (base64), nunca por caminho de pasta. Senão, as imagens somem em outro computador.
- **Página do Claude** (link privado que a pessoa compartilha quando quiser; ver o guia de páginas do kit): o mesmo HTML. Todo painel já tem claro e escuro com o botão; lá ele também obedece ao `data-theme` da página (`DESIGN.md`, seção 2).
- **Painel que se atualiza sozinho** (servidor, login, banco de dados) é outro projeto, da Tecnologia. Avise antes de propor.

### Regra 21. Conferir na tela

Antes de entregar, abra o painel e tire uma foto da tela. Confira:
- o logo na proporção certa (largura ÷ altura ≈ 8,5) e nítido, nunca esticado;
- se o título de cada bloco diz o que os dados mostram (no exemplo, o primeiro título do funil contradizia os próprios números);
- textos que se sobrepõem ou cortam;
- gráficos vazios;
- rolagem sobrando;
- os dois modos, claro e escuro;
- a largura de celular (390px) **e a de 320px**, sem nada cortado ou vazando para o lado;
- **o teclado:** com Tab, todo botão mostra o anel de foco, e a ordem segue a tela;
- **o toque:** todo botão com área de 44px;
- **o leitor de tela:** cada botão com nome (verbo e objeto) e estado (`aria-pressed`, `aria-expanded`); gráfico com `role="img"` e uma frase no `aria-label`;
- **o movimento:** nada se mexe sozinho por mais de 5s (WCAG 2.2.2).

Regra ampliada em 19/11/2026 (320px, teclado, toque, leitor de tela, 5s).

O PDF não basta.

---

## Checklist ao fechar cada rodada

- [ ] Ficha respondida? O número herói é um só?
- [ ] Algum dado pessoal de cliente, comissão ou repasse no arquivo? Tirar (Regra 3).
- [ ] Algum número inventado? Algum total copiado em vez de recalculado? (Regras 4 e 5)
- [ ] Os 3 números conferidos com a fonte e listados?
- [ ] Formato brasileiro em tudo (R$, %, datas, variação com ▲/▼)?
- [ ] Dados com um registro por linha? Mapa do arquivo atualizado? (Regras 7 e 8)
- [ ] Gráficos com as cores na ordem, legenda, valor ao passar o mouse, sem dois eixos?
- [ ] Mudança visual aprovada nesta rodada ficou só neste painel, com a sugestão para a Estratégia e Risco se valer para todos (Regra 14)?
- [ ] Foto da tela conferida nos dois modos, claro e escuro, no celular (390 e 320px)?
- [ ] Teclado (anel de foco), toque de 44px e nome com verbo e objeto em cada botão?
- [ ] Um fato, uma redação: o mesmo número ou período escrito igual em todo lugar?
