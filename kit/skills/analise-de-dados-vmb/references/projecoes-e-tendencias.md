# Tendências, sazonalidade e projeções

A Asimov não ensina previsão com sazonalidade. Este guia segue a prática padrão de previsão (Hyndman, "Forecasting: Principles and Practice") e foi adaptado para dados mensais de uma corretora, com 2 a 5 anos de histórico.

## 1. Preparar a série (onde mais se erra)

- **Escolha a unidade e a métrica.** Mês, quase sempre. Diga qual valor está somando: P.A., prêmio mensal, 1ª parcela, número de apólices ou receita. Diga também qual data vale: venda, emissão ou implantação. Data diferente dá outra série.
- **Mês incompleto.** O último mês da exportação quase nunca está fechado. `serie_mensal()` avisa. Tire esse mês da tendência e da projeção, ou compare só os mesmos dias do mês anterior.
- **Meses sem movimento** contam como zero (`serie_mensal` preenche). Zero não é o mesmo que falta de dado: se o sistema não existia ou a exportação não cobre o período, corte o período.
- **Rupturas.** Mudanças que alteram o patamar distorcem a tendência: um produto novo, um assessor que entrou ou saiu, uma regra comercial nova, a migração de sistema, a mudança de escritório. Pergunte a quem pediu se houve alguma. Para projetar, use o período depois da ruptura ou marque a ruptura no gráfico.
- **Extremos.** Um contrato PJ ou uma apólice muito grande num mês vira pico. Mostre com e sem esse caso, ou trate-o à parte ("sem o contrato X, o mês ficou em linha").
- **Valores nominais.** Crescimento em R$ inclui a inflação. Para períodos longos, mencione isso; corrigir pelo IPCA é opcional.

## 2. Ler a série (antes de projetar)

1. **Linha mês a mês com a média de 3 meses** (`grafico_serie`): mostra a direção sem o ruído de cada mês.
2. **Acumulado de 12 meses** (`acumulado_12m`): cada ponto soma os 12 meses anteriores. Tira a sazonalidade e mostra a tendência de fundo. É a melhor linha para dizer "estamos crescendo".
3. **Mesmo mês do ano anterior** (`ano_contra_ano`): compara outubro com outubro. Também mostra o acumulado do ano contra o mesmo período do ano anterior ("até setembro, +20%").
4. **Sazonalidade** (`decompor`, com 24 meses ou mais): separa tendência, sazonalidade e resto, e informa a "força" de cada uma. Acima de cerca de 60% é marcante. Responde se dezembro é sempre forte e se janeiro é sempre fraco.
5. **Ritmo de crescimento:**
   - variação do acumulado de 12 meses contra 12 meses antes;
   - crescimento médio ao ano (CAGR) = (fim / início)^(1/anos) − 1;
   - para crescimento composto, uma reta no log do valor.

## 3. Projetar

Use `projetar(serie, horizonte)`. Ele faz o que um bom analista faria:

1. **Separa o fim da série como teste.** São os últimos 3 a 12 meses, que o modelo não vê.
2. **Testa vários modelos nesses meses:**
   - regras simples (repetir o último mês, média dos 3 últimos, mesmo mês do ano anterior);
   - tendência linear;
   - tendência com sazonalidade por regressão;
   - Holt (tendência amortecida);
   - Holt-Winters (tendência amortecida com sazonalidade).

   Os modelos com sazonalidade só entram com 24 meses ou mais de treino.
3. **Escolhe o de menor erro médio** e mostra o placar, com o erro em R$ (MAE) e em % (MAPE). Se o vencedor ganha das regras simples por menos de 10%, avisa: nesse caso a projeção acrescenta pouco a "repetir o padrão".
4. **Refaz o modelo com a série inteira** e projeta com faixa. A faixa padrão é de 80%: "com 80% de chance fica entre X e Y".

`fechamento_do_ano(serie, ano)` soma o realizado com a projeção dos meses que faltam. A faixa do total é a soma das faixas mensais, o que a deixa conservadora (larga).

### Regras de bolso

| Histórico | O que dá para fazer |
|---|---|
| Menos de 12 meses | Média recente e tendência linear, só indicativas. Sem sazonalidade. |
| 12 a 23 meses | Tendência (linear ou Holt). Sazonalidade só como observação ("dez/25 foi forte"), não como modelo. |
| 24 meses ou mais | Modelos com sazonalidade. Decomposição. |
| 36 meses ou mais | Projeção de 12 meses razoável. Dá para testar com 12 meses de teste. |

- **Horizonte:** até metade do histórico. A faixa se abre com o tempo, por isso confie mais nos primeiros meses.
- **Sempre a faixa, nunca só o número.** Diga as premissas: "supõe que o time e o mix de produtos sigam como em 2026".
- **Cenários** ajudam a decidir. O base é a projeção; o pessimista e o otimista são os limites da faixa ou uma premissa explícita, como "se a conversão voltar a 30%" ou "com 5 assessores a mais".
- **Atualize todo mês** e compare o projetado com o realizado. Um modelo que erra sempre para o mesmo lado está viesado.
- **Total ou por partes?** Projetar o total costuma acertar mais. Projetar por assessor ou produto serve para explicar, mas a soma das partes erra mais. Se fizer por partes, ajuste para bater com o total.
- **Meta:** compare a meta com a faixa. Se a meta está acima do limite superior, ela pede algo que o histórico não mostra; diga o que precisaria mudar.

## 4. O que explica a variação

Quando o número sobe ou cai, a pergunta seguinte é sempre "por quê?".
1. **`contribuicao(df, grupo, valor, periodo, antes, depois)`** mostra que parte da variação cada grupo explica (seguradora, produto, assessor, ramo). As partes somam 100%.
2. **Volume ou ticket?** Valor = quantidade × valor médio. Separe os dois: "cresceu porque vendemos mais apólices (+25%) ou porque o P.A. médio subiu (+10%)?". Variação do total ≈ efeito quantidade + efeito ticket + interação.
3. **Mix:** se o mix muda (mais vida, menos auto), a média geral muda mesmo sem nenhum produto mudar. Compare dentro de cada produto.
4. **Depois aprofunde** no grupo que mais mexeu, aplicando o ciclo de novo.

## 5. Taxas no tempo (conversão, cancelamento)

- Mostre a taxa do mês com o n do mês. Com base mensal pequena, use trimestre ou média móvel.
- `taxa()` dá a faixa de Wilson. Um mês fora da faixa dos meses anteriores é sinal; dentro da faixa é variação normal.
- **Safra (coorte):** para conversão e cancelamento, agrupe pelo mês de entrada do lead ou da apólice e acompanhe essa safra ao longo do tempo. Isso evita comparar safras novas, que ainda não tiveram tempo de converter, com safras antigas.

## 6. Correlação no tempo

- **Duas séries que crescem sempre parecem correlacionadas** (correlação espúria): número de assessores e P.A., por exemplo. Use `correlacao_de_variacoes(a, b)`, que compara as variações mês a mês e testa defasagens ("b mexe 1 ou 2 meses depois de a?").
- Defasagem faz sentido de negócio: reunião R1 → R2 → proposta → implantação leva semanas. A correlação com 1 ou 2 meses de atraso pode ser mais forte que a do mesmo mês.
- Mesmo com correlação nas variações, não é causa. Use como pista para conversar com o time.

## 7. Como escrever para quem vai ler (exemplos com números inventados)

- "Pelo ritmo dos últimos 12 meses, o ano deve fechar entre R$ 4,2 mi e R$ 4,8 mi (mais provável R$ 4,5 mi)."
- "O modelo foi testado nos últimos 12 meses e errou em média 12%."
- "Dezembro costuma vender cerca de 50% acima de um mês médio; janeiro, 20% abaixo."
- "A tendência de fundo (12 meses) cresce cerca de 3% ao mês."
- Evite "o modelo prevê": diga "pelo padrão do histórico". Evite "certeza", "vai dar".
