# Notas D: projetos 11, 12, 13 e apostila de matemática (Asimov, Analista de Dados)

Fonte: notebooks de solução (cardio, Wish, ações) e apostila 07. Resumo em palavras próprias, com avaliação crítica do que serve (e do que falta) para analisar produção de seguros da VMB.

---
## 1. Projeto 12: Vendas do marketplace Wish (o mais aplicável)

**Pergunta de negócio:** uma empresa quer revender no Wish e pergunta "que fatores definem o sucesso de um produto?". Base: 1 linha por produto (preço, preço de varejo, unidades vendidas, nota, selos, tags, frete, estoque, nota do vendedor).

**Caminho da solução**
1. **Seleção de colunas** relevantes (de ~43 para ~22). Descarta URLs, imagens, ids.
2. **Qualidade:** `info()`, `isna().sum()`. Nulos em cor, tamanho, país de origem preenchidos com `""`; `has_urgency_banner` nulo vira 0 (nulo = "não tem").
3. **Tipo de coluna:** separa categóricas e numéricas usando `describe().columns`.
4. **Distribuições:** countplot (categóricas) e histograma (numéricas), uma a uma, para ver forma, assimetria e anomalias.
5. **Ajuste fino:** `units_sold` é discreta e "em degraus" (10, 50, 100, 1000...), ou seja, faixa e não valor exato. Valores abaixo de 10 foram agrupados em 10. Tags (texto) tratadas com nuvem de palavras e contagem.
6. **Variável de resultado criada:** `income = price * units_sold` (faturamento estimado). Olha quantis (de 0 a 100% em 10 passos) e compara média x mediana. Conclusão do curso: com cauda longa, a mediana é a referência; a média é puxada por poucos campeões.
7. **Rótulo binário "sucesso":** `income > 7000` (corte arbitrário, escolhido olhando a distribuição). Todas as hipóteses são testadas comparando o grupo sucesso (1) com o grupo não-sucesso (0).
8. **Hipóteses testadas** (sempre sucesso x não-sucesso):
   - Desconto (`retail_price - price`): histogramas sobrepostos por grupo.
   - Ad boost: `value_counts` do flag em cada grupo.
   - Nota (rating): histogramas sobrepostos.
   - Selos (qualidade, envio rápido, quantidade): `groupby` + `pivot_table` de contagens.
   - Quantidade de tags (`len(split(","))`): histograma por grupo.
   - Tags mais frequentes em sucesso x fracasso: nuvem de palavras e `value_counts().head()`.
   - Frete expresso e número de países atendidos.
9. **Modelo:** RandomForestClassifier com GridSearchCV (cv=5) prevendo `success` a partir de ~15 variáveis; avaliação com `classification_report` e matriz de confusão; **importância das variáveis** (feature importance) e **SHAP** para ver direção e peso de cada driver.

**Padrões reaproveitáveis (produção de seguros / VMB)**
- **Faturamento = preço x quantidade** vira **P.A. (prêmio anualizado) = prêmio x apólices**, por assessor, produto, seguradora, mês.
- **Definir "campeão" por quantil/mediana**, não por média. Ex.: campeões = top 20% de P.A.; comparar o perfil deles com o resto.
- **Comparação por grupo** (campeão x demais) para cada driver: tempo de casa do assessor, nº de reuniões R1/R2, ticket médio, conversão R2, perfil do cliente (idade, renda, dependentes, médico/empresário), canal de origem, seguradora, produto.
- **Razão e diferença como variável nova:** desconto = diferença entre preço cheio e praticado; análogo: prêmio proposto x prêmio contratado, cotação inicial x final, taxa de conversão = R2/R1.
- **Efeito de nota/selo** = efeito de qualidade percebida; análogo: NPS, tempo de resposta, número de contatos até fechar.
- **Contagem de atributos** (tags) = quantas coberturas/produtos por cliente (cross-sell): clientes com mais produtos têm maior P.A. e menor cancelamento?
- **Importância de variáveis (random forest + SHAP)** como etapa final para ranquear drivers, depois de olhar os gráficos.

**Limites do que o curso faz (importante não copiar):**
- Só **compara distribuições visualmente** e não calcula correlação, teste estatístico ou intervalo de confiança. Ver "diferença" no histograma não prova nada.
- O corte de sucesso (7.000) é arbitrário e **vaza**: `income` depende de `units_sold`, mas o modelo usa `price` como variável. Ele "acerta" em parte por construção (preço entra no rótulo).
- **Correlação não é causa:** ad boost e selos podem ser consequência do sucesso (quem vende bem investe em anúncio), não causa.
- `train_test_split` sem `random_state` e sem estratificar: resultado muda a cada execução; classes desbalanceadas (poucos "sucessos") exigem olhar precisão/recall e não só acurácia.
- Nada sobre **tempo** (a base é uma foto de um mês). A pergunta "tempo de existência do produto" ficou na lista e não foi respondida.

---
## 2. Projeto 11: Risco de doença cardíaca (classificação)

**Pergunta:** dado um conjunto de exames e hábitos (idade em dias, altura, peso, gênero, pressão sistólica/diastólica, colesterol, glicose, fumo, álcool, atividade), prever `cardio` (0/1). ~70 mil linhas.

**Caminho:** descrição das variáveis (objetivas, de exame, subjetivas, alvo) > boxplots das numéricas (idade/365, peso, pressões) > barras das categóricas, com rótulos legíveis > `X`/`Y` > `train_test_split(test_size=0.33, random_state=42)` > RandomForest (20 árvores, profundidade 4) > `predict_proba` para um caso (risco em %) > relatório de classificação + matriz de confusão > **permutation importance** (no teste) + **SHAP** (summary e force plot de um indivíduo).

**Reaproveitável para seguros (subscrição/risco, retenção, propensão):**
- **Propensão em vez de rótulo:** `predict_proba` dá probabilidade (0-100%), mais útil que sim/não. Aplicações: propensão de compra de vida, de cancelamento/lapso, de aceitar R2.
- **Explicação individual (force plot):** por que ESTE cliente tem risco alto/propensão alta. Serve para o assessor priorizar carteira.
- **Importância por permutação** é mais honesta que a importância interna da árvore (mede queda de desempenho no teste ao embaralhar a variável).
- **Matriz de confusão:** em risco, custa mais o falso negativo (não ver o problema). Escolher a métrica pelo custo do erro.

**Armadilhas que o notebook deixa passar:**
- Boxplots mostram **outliers evidentes** (pressão sistólica/diastólica absurdas, peso/altura implausíveis) e a solução **não limpa nada**. O modelo treina com lixo. Sempre tratar antes.
- `age` em dias (converter /365); `gender` como código sem dicionário claro (1/2); categorias ordinais (colesterol 1-3) tratadas como números.
- Sem validação cruzada e sem comparar com modelo simples de referência (baseline, ex.: regressão logística). Floresta rasa (profundidade 4) = modelo propositalmente simples.
- Dados de saúde: cuidado de privacidade (LGPD) ao usar dados reais de clientes.

---
## 3. Projeto 13: Ações com pandas (séries temporais)

**Pergunta:** como se comportam as 10 maiores ações do Ibovespa? Há padrão após dia de queda? Uma estratégia de dividendos bate a carteira igualitária?

**Passos da solução**
1. Dados de preço pelo `yfinance` (`Ticker.history(period="max")`, `Tickers` para vários). Lista do Ibovespa vem de CSV da B3 (código, tipo, quantidade teórica, participação %, vírgula decimal e ponto de milhar).
2. **Top 10 por peso:** `sort_values("Part. (%)").tail(10)`; código de cada ação + ".SA".
3. **Painel largo:** um dicionário de DataFrames, depois `rename(columns={"Close": ticker})` e `join(how="outer")` por índice de data. Resultado: linhas = datas, colunas = ativos.
4. `df_data.dropna().index[0]` = primeira data em que todos já existiam (início comum para comparar).
5. **Retorno diário:** `df_data / df_data.shift(1) - 1` (equivale a `pct_change()`).
6. **Pior dia:** `df_ret.idxmin()` (data) e `df_ret.min()` (valor).
7. **Condicional ao dia anterior:** `df_ret[df_ret.shift(1) < 0]` = retorno de hoje dado que ontem caiu; média, desvio e histograma com `kde`. Repetido com queda > 1%.
8. **Dividend yield anual:** dividendos somados por ano (`groupby(year).sum()`) / último preço do ano (`groupby(year).last()`).
9. **Estratégia:** a cada ano, comprar as 3 maiores pagadoras do ano anterior; retorno anual da carteira vs. média das 10; `cumprod()` para acumulado; gráfico das duas curvas.

**Técnicas de série temporal efetivamente presentes:** índice de datas, `shift`, retorno percentual, `idxmin`, `groupby` por `index.year`, `last()`, `cumprod()`, `join` outer. Média e desvio condicionais.

**NÃO aparece no material** (apesar do título): médias móveis (`rolling`), `resample`, `pd.to_datetime`/parse (o yfinance já entrega índice datetime), volatilidade anualizada, drawdown, correlação entre ativos, decomposição, previsão. O notebook "copy1" é só a versão de exercício da mesma solução (sem respostas).

**O que falta para projeção real com sazonalidade (produção de seguros tem forte sazonalidade: fim de ano, janeiro, campanhas de seguradora, bônus):**
- `df.resample("M").sum()` para agregar vendas diárias em mês; `pd.to_datetime(df.col, dayfirst=True)`.
- `rolling(3 ou 12).mean()` para suavizar; comparar ano contra ano (YoY), não mês contra mês anterior.
- Decomposição tendência + sazonalidade + resíduo (`statsmodels.tsa.seasonal.seasonal_decompose`), e modelos de projeção (Holt-Winters/ETS, SARIMA, Prophet), validados em **janela fora da amostra** (treinar até mês X, testar nos seguintes), com erro (MAPE).
- Intervalo de confiança da projeção, não só número único.
- Para base curta (3 ou 4 anos de série mensal), preferir métodos simples: sazonalidade média por mês x tendência linear, e declarar a incerteza.

**Alertas do próprio projeto:** a estratégia do exercício 10 ignora custos, impostos e viés de sobrevivência (só ações que existem hoje); média condicional após queda pode ser ruído. Retorno de um dia depende do anterior só se houver correlação serial; o curso não testa isso.

---
## 4. Padrões de limpeza de dados (código nosso, para pandas)

```python
df = df.drop_duplicates()                              # duplicatas exatas
df = df.drop_duplicates(subset=["apolice"], keep="last")  # chave de negócio
df.isna().mean().sort_values(ascending=False)          # % de nulos por coluna
df["canal"] = df["canal"].fillna("não informado")      # nulo com significado
df["flag"]  = df["flag"].fillna(0)                     # nulo = não tem
df = df.dropna(subset=["premio"])                      # nulo no que importa
# tipos
df["data"]  = pd.to_datetime(df["data"], dayfirst=True, errors="coerce")
df["premio"] = (df["premio"].astype(str).str.replace(".", "", regex=False)
                .str.replace(",", ".", regex=False).astype(float))   # formato BR
# texto/categorias
df["produto"] = (df["produto"].str.strip().str.lower()
                 .str.normalize("NFKD").str.encode("ascii","ignore").str.decode("ascii"))
df["seguradora"] = df["seguradora"].replace({"seguradora alfa s.a.": "seguradora alfa"})
# valores impossíveis e outliers
df = df[(df["idade"].between(0, 110)) & (df["premio"] > 0)]
q1, q3 = df["premio"].quantile([.25, .75]); iqr = q3 - q1
fora = ~df["premio"].between(q1 - 1.5*iqr, q3 + 1.5*iqr)   # marcar, não apagar às cegas
# faixas (variável discreta/"em degraus")
df["faixa"] = pd.cut(df["premio"], [0, 1e3, 5e3, 2e4, float("inf")],
                     labels=["até 1k", "1-5k", "5-20k", "20k+"])
# campo de lista em texto ("a,b,c")
df["n_itens"] = df["itens"].fillna("").str.split(",").str.len()
itens = df["itens"].str.split(",").explode().str.strip().value_counts()
```
Regras: (a) descobrir o que o nulo significa antes de preencher (zero, "não se aplica" ou dado perdido); (b) no curso, valor abaixo do mínimo foi igualado ao mínimo, uma decisão que precisa ser dita no relatório; (c) outlier de negócio (apólice gigante real) é informação, não erro: marcar e analisar separado; (d) conferir totais (soma de P.A.) antes e depois da limpeza.

---
## 5. Probabilidade e estatística da apostila 07 (para decisão de negócio)

- **Processo aleatório e evento:** situação incerta com resultados possíveis. Probabilidade = frequência esperada ao repetir muitas vezes. Entre 0 e 1; soma de todos os eventos = 1 (se não somar, o modelo está errado). Ex.: chance de fechar após a R2.
- **Lei dos grandes números:** a proporção observada só se aproxima da real com amostra grande. Conversão de 100% em 3 reuniões não diz nada; 30% em centenas de reuniões diz. Nunca ranquear assessor por taxa com poucas observações.
- **Distribuição de probabilidade:** tabela/gráfico com a chance de cada resultado (soma 1). Discreta (nº de apólices) x contínua (valor do prêmio; só faz sentido falar de faixa, não de valor exato).
- **Nem tudo é normal:** renda e prêmio têm cauda longa (muitos pequenos, poucos enormes); modelos adequados: log-normal (valores positivos assimétricos), Poisson (nº de eventos por período, ex.: sinistros ou fechamentos por semana), exponencial (tempo até um evento, ex.: tempo até cancelar). Em cauda longa, usar mediana e quantis.
- **Independência:** P(A e B) = P(A) x P(B) só se os eventos não se influenciam. Cuidado ao multiplicar probabilidades de etapas do funil como se fossem independentes.
- **Probabilidade condicional:** P(A|B) = P(A e B) / P(B). A chance muda conforme o grupo: conversão dada a profissão, dada a faixa de renda, dado que o cliente veio por indicação. É a base de segmentar.
- **Esperança (valor esperado):** média ponderada pelas probabilidades, E(X) = soma de P(x) · x. Decisão: valor esperado de uma reunião = P(fechar) x prêmio médio; compara ações com custos diferentes. A moda é o valor mais frequente e pode diferir bastante da média.
- **Variância e desvio padrão:** média dos quadrados dos desvios; o desvio padrão volta à unidade original. Sensível a extremos. Dois assessores com mesma média mensal e desvios diferentes têm risco de entrega diferente; coeficiente de variação (desvio/média) compara escalas.
- **Curva normal e regra 68-95-99,7:** com média μ e desvio σ, ~68% dos valores caem em μ±1σ, ~95% em ±2σ, ~99,7% em ±3σ. Serve para detectar atípicos (acima de 3σ) **quando o dado é aproximadamente em sino**.
- **Verossimilhança:** mede o quanto os dados se parecem com uma distribuição escolhida; o melhor ajuste maximiza isso (daí saem média e desvio). Base dos modelos estatísticos; para uso prático, basta saber que "ajustar modelo" é isso.
- (Derivadas/otimização, álgebra linear: conceito de custo e gradiente por trás do treino de modelos; não necessário para a rotina.)

---
## 6. Armadilhas apontadas no material (e as que o material deixa passar)

**Apontadas explicitamente**
- Conclusão com **poucas observações** é frágil (lei dos grandes números).
- **Média x mediana** em distribuição assimétrica: usar a mediana.
- Nem todo dado é normal; escolher a distribuição pelo formato do histograma.
- Variância é sensível a pontos extremos.
- Pergunta do exercício de ações: "você acredita que seria uma boa estratégia?" (convida a duvidar do resultado).

**Que o material não trata e o analista deve cobrir**
- Correlação x causalidade; variável que vaza o resultado; corte arbitrário de "sucesso".
- Teste de significância e intervalo de confiança antes de afirmar diferença entre grupos.
- Validação fora da amostra e baseline simples antes de modelo complexo.
- Sazonalidade, comparação ano contra ano, base curta.
- Limpeza de outliers antes de modelar (caso cardio).
- Viés de sobrevivência e amostra enviesada (só ações atuais, só clientes que compraram).
- Desbalanceamento de classes: acurácia enganosa; olhar precisão/recall.

## 7. Roteiro sugerido para uma análise de produção da VMB (síntese)
1. Definir a unidade (apólice, cliente, assessor-mês) e a métrica (P.A., nº de apólices, conversão R2).
2. Limpar (seção 4) e conferir totais.
3. Distribuição da métrica (histograma, quantis, média x mediana).
4. Ranking + concentração (quanto do P.A. vem dos top 10%).
5. Comparar campeões x demais por driver (tabelas cruzadas; tamanho de amostra ao lado de cada taxa).
6. Série mensal: `resample`, média móvel, YoY, sazonalidade; projeção simples com faixa de incerteza.
7. Correlações com cautela; modelo (floresta + SHAP) só para ranquear drivers; sempre dizer o que não prova.
