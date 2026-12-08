# Notas B: EDA, correlação e regressão linear (Asimov Academy, "Análise Exploratória de Dados")

Fonte: apostila (77 págs.) + 15 notebooks (01 a 15), todos com a pesquisa de desenvolvedores do Stack Overflow 2022 (73 mil linhas, 79 colunas) como exemplo. Notas destiladas para aplicar em dados da VMB (carteira, prêmio anual, produção, assessores, apólices).

**Convenção**: itens marcados **[extra]** NÃO estão no curso. São complementos nossos (boa prática estatística) para cobrir lacunas. O curso **não ensina**: Kendall, R², resíduos, valor-p, `statsmodels`, faixas de corte para "correlação forte/fraca", séries temporais. Tudo isso aparece aqui só como [extra].

---

## 1. Checklist de EDA (ordem de trabalho)

Objetivo da EDA (nb 01): entender a "cara" dos dados antes de qualquer conclusão. Perguntas-guia: como a tabela está estruturada? que tipos? os valores são válidos? o que dá para excluir e por quê? e, principal, **que insights saem daí**. É exploração aberta: muitos dados, muitas perguntas, sem hipótese fechada.

### Passo 1. Ler os dados (nb 02)
- `df = pd.read_csv(caminho, index_col='ID')` (usar a coluna identificadora como índice).
- Se houver dicionário de dados (no curso, `survey_results_schema.csv`), ler e limpar (o curso removeu HTML das descrições com regex). **Entender o significado de cada coluna antes de analisar.**
- [extra] Em Excel: `pd.read_excel`; conferir separador decimal e encoding (CSV brasileiro costuma ser `sep=';'`, `decimal=','`).

### Passo 2. Entender a tabela (nb 03)
| O que olhar | Chamada |
|---|---|
| Linhas, colunas, tipo de cada coluna, não-nulos | `df.info()` |
| Nulos por coluna (contagem) | `df.isna().sum()` |
| Nulos em % ordenado | `(df.isna().sum()/len(df)).sort_values(ascending=False)` |
| Gráfico dos nulos | `sns.barplot` com % de nulos por coluna, `plt.xticks(rotation=80)` |

- Regra do curso: colunas quase todas `object` = texto. Nulos podem passar de 50% em algumas colunas; **no curso seguem com os dados assim, mas na vida real decide-se entre remover linhas/colunas ou preencher** (e documentar).
- Colunas 100% nulas não servem: descartar (`describe()` vai mostrá-las vazias).
- [extra] Também checar: `df.duplicated().sum()` (duplicados), `df.nunique()` (cardinalidade), `df.dtypes` (datas lidas como texto, números lidos como texto por causa de vírgula/"R$"). O curso só toca na cardinalidade de passagem: a coluna de múltipla escolha tinha 25 mil valores únicos, ou seja, **coluna com combinações separadas por `;` não é categoria "limpa"**.

### Passo 3. Explorar colunas numéricas (nb 04)
- Selecionar: `df.select_dtypes('number')`. Atenção: `'int'` e `'float'` são distintos; `'number'` pega ambos.
- Resumo: `df[['col1','col2']].describe().round(2)` (selecionar só colunas de interesse; colunas sem sentido, como IDs e a moeda local quando existe versão convertida, poluem).
- **Leitura de média vs mediana**: se mediana (50%) < média, valores altos puxam a média: distribuição assimétrica com cauda à direita. (No curso: experiência média ~10 anos, salário médio ~US$ 170 mil, ambos com mediana abaixo da média.) Em dados de dinheiro, **preferir mediana** para o "valor típico".
- `describe()` ignora nulos por padrão.

### Passo 4. Explorar colunas categóricas (nb 05)
- Colunas de texto vêm como `object` (pandas só criou o tipo `string` na 2.0; `astype('string')` transforma NaN em `<NA>`).
- Frequências: `df['col'].value_counts(normalize=True, dropna=False)`. `normalize` dá fração; **`dropna=False` mostra quanto não respondeu** (no curso: 19% em RemoteWork).
- Valores possíveis: `df['col'].unique()`.
- Cruzar duas categorias: `df[['A','B']].value_counts().sort_index()`. Quanto mais colunas, mais subdivisões e mais difícil de ler.

### Passo 5. Limpar para comparar (nb 08)
- Ver cardinalidade antes de segmentar: **poucas categorias são boas para segmentar; categorias demais fragmentam**.
- Categorias "não informativas" (`Prefer not to say`, nulos): medir o peso com `value_counts(normalize=True, dropna=False)`. No curso eram <4%, então foi aceitável excluir. **Decidir pelo tamanho, não por instinto.**
- Para faixas que precisam ficar ordenadas, mapear para rótulos que ordenam alfabeticamente (`'[18 - 24]'`, `'[25 - 34]'`...) com `df['col'].map(dicionario)`.
- Filtrar: `df2 = df.loc[df['faixa'] != '[?? - ??]']`.
- Gráficos do matplotlib/seaborn já ignoram nulos sozinhos.

### Passo 6. Visualizar distribuição (nbs 06 a 10): ver seção 2.
### Passo 7. Relacionar variáveis (nbs 11 a 15): ver seções 3 e 4.
### Passo 8. Registrar insights
O curso insiste: o valor da EDA é o insight que tabela não mostra. Exemplo do nb 07: o histograma com KDE mostrou picos em múltiplos de 5 anos, concluindo que **as pessoas arredondam ao responder** (a hipótese de amostra enviesada foi descartada como pouco plausível). Moral: dado declarado por pessoa (idade de carteira, tempo de casa, patrimônio estimado) tende a vir arredondado; isso afeta médias e correlações.

---

## 2. Como ler cada gráfico

### Boxplot (nb 06)
- Caixa = Q1 (25%), mediana (50%) e Q3 (75%). Bigodes e pontos isolados = fim da faixa "normal" e outliers.
- **Outliers pelas cercas de Tukey** (padrão do seaborn): ponto é outlier se passa de `1.5 × IQR` além de Q3 (e abaixo de Q1), onde IQR = Q3 − Q1. Ajuste com `whis` (ex.: `whis=3.0` é mais tolerante).
- Qual `whis` usar? "Depende do seu conhecimento dos dados." O curso avisa: **Tukey funciona melhor com dados simétricos; em dado assimétrico acusa outliers demais** (foi o caso de WorkExp).
- O que concluir: onde está a metade central, se há assimetria (mediana descentrada na caixa, bigode longo de um lado), quantos extremos existem.
- Limitação: não mostra quantos pontos há nem a forma (picos). Truque do curso: sobrepor pontos individuais com ruído (jitter) via `sns.scatterplot`, para ver concentração.

### Histograma (nb 07)
- Agrupa em *bins*; altura = contagem. Mostra a forma: concentração, cauda, múltiplos picos.
- **O tamanho do bin é decisão sua**: se o dado é inteiro (anos), use `binwidth=1` para cada barra ser exatamente um valor; sem isso, o seaborn escolhe o corte e pode misturar valores.
- `kde=True` adiciona a curva suavizada (estimativa de densidade por kernel): não assume nenhuma distribuição, só desenha o contorno. Serve para revelar ondulações/picos. Se o dado vier de uma normal, o KDE a recupera.
- O que concluir: assimetria, concentração nos valores baixos, picos anômalos (arredondamento, preços de tabela, limites de contrato).

### Comparando histogramas (nb 08)
- Segmentar com `hue='categoria'` (+ `hue_order` para ordem estável).
- **Armadilha**: com contagem bruta, grupos grandes parecem "maiores". Para comparar *forma*, usar `stat='density', common_norm=False` (cada grupo normalizado por conta própria).
- Quando as curvas se sobrepõem muito, olhar o KDE: no curso, só ele mostrou preferência leve por presencial até 5 anos de carreira, depois migração para remoto.
- Leitura típica: o segmento mais velho tem distribuição deslocada; checar se o deslocamento é "óbvio" (idade vs experiência) antes de chamar de descoberta.

### Violino (nb 09)
- Violino = histograma espelhado (forma/KDE) + informação de quantis. Junta o que o boxplot e o histograma dizem separados. Dá para desenhar `axvline` em Q1/Q2/Q3 e na média para ver a relação direta entre os dois gráficos.
- Comparar grupos: `sns.violinplot(data=df, x='num', y='cat')` (um violino por categoria).
- Variável binária: `hue='flag', split=True` (metade esquerda e direita do violino = os dois valores).
- Parâmetro `bw` (largura de banda): alto = curva suave/generaliza; baixo = mostra todo o ruído e picos. Ajuste para não enxergar detalhe que é ruído (nem esconder picos reais).
- Após ver o padrão, **confirmar com número**: `df.groupby(['A','B'])['num'].agg(['mean','median'])`.
- Exemplo do curso: quem já usou Python é ligeiramente mais novo em todos os regimes de trabalho, explicado por Python ter se popularizado depois. Sempre buscar a explicação de contexto.

### Normalidade e dispersão (nb 10)
- **Normalidade** = formato de sino. Muitos testes e modelos a assumem, por isso verificar na EDA. Parâmetros da normal: média (posição do pico) e desvio padrão (largura).
- Como o curso checa (visualmente, **sem teste estatístico**): sobrepor ao histograma (`stat='density'`) a curva `norm.pdf(xs, loc=media, scale=desvio)` com a média e o desvio do próprio dado. Se as formas divergem, não é normal.
- Métricas (pandas):
  - `Series.skew()` assimetria: 0 = simétrica; **>0 cauda à direita; <0 cauda à esquerda**.
  - `Series.kurtosis()` curtose (excesso): 0 = normal; **>0 pico afunilado (leptocúrtica); <0 achatada (platicúrtica)**.
  - Normal simulada (`norm().rvs(10_000)`) dá valores ≈ 0 em ambas, usada como régua de comparação.
- **Transformação logarítmica** para assimetria positiva (valores monetários, prêmios, patrimônio): `np.log(serie)`. Filtrar zeros/negativos antes (log(0) indefinido). No curso a log-experiência ficou **mais próxima, mas ainda não normal**: reportar skew/kurtosis antes e depois.
- [extra] Para um veredito formal: `scipy.stats.shapiro` / `normaltest` (amostras grandes rejeitam normalidade por qualquer desvio mínimo; confie mais em gráfico + skew/kurtosis). Regra prática comum: |skew| > 1 já é assimetria forte.

### Gráficos de densidade 2D, pairplot, jointplot (nbs 12 e 13)
- Histograma 2D (`sns.histplot(x=, y=, cmap='viridis', cbar=True)`): mostra **densidade** de pontos, útil quando o scatter vira mancha. Quanto mais a densidade se alinha numa diagonal, maior a correlação.
- `sns.pairplot(df[cols], hue=, diag_kind='kde', plot_kws={'alpha':0.5})`: matriz de scatters (correlação) + distribuição de cada variável na diagonal. **Limitar a ~5 colunas numéricas** (lento e ilegível acima disso).
- `sns.jointplot(x=, y=, kind='scatter'|'hist'|'kde', hue=)`: um par de variáveis com as distribuições nas margens. Dá para sobrepor camadas (`g.plot_joint`, `g.plot_marginals`).
- Em `hue` com desbalanceamento, `common_norm=False` evita que o grupo pequeno desapareça.

---

## 3. Correlação

### Conceito e gráfico (nb 11)
- A e B são correlacionadas quando, em média, a subida de A vem junto com subida (positiva) ou descida (negativa) de B. Tendência, não regra: há exceções.
- Primeiro passo é sempre o **scatter** (`sns.scatterplot(x=, y=)`). O número só resume o que o gráfico mostra.
- **Correlação NÃO implica causa e efeito**: é só vínculo matemático. Exemplo do curso: ter mais de um banheiro correlaciona com renda alta, mas construir outro banheiro não aumenta salário. (Em seguros: clientes com mais apólices tendem a ter mais patrimônio; vender mais apólices não cria patrimônio. Pode haver variável oculta.)

### Coeficiente de Pearson (r) (nbs 11 e 14)
- Intervalo −1 a +1: **+1 positiva perfeita; 0 sem correlação; −1 negativa perfeita**; intermediários = fraca/moderada. O curso **não define faixas numéricas** ("fraca", "forte"); apenas fala em "correlação baixa", "alta", "praticamente zero".
- [extra] Convenção usual, não do curso: |r| < 0,3 fraca; 0,3 a 0,7 moderada; > 0,7 forte. Tratar como orientação, e **dependente do contexto**.
- Mede relação **linear/proporcional**. Fórmula implícita: covariância dividida pelo produto dos desvios padrão; depende dos valores absolutos (por isso é "paramétrico").
- Cálculo: `from scipy.stats import pearsonr; r, p = pearsonr(x, y)` (precisa de dados sem NaN). Em DataFrame: `df.corr()` (padrão Pearson), ou `df[['a','b']].corr()`.

### Coeficiente de Spearman (nb 14)
- Mesma ideia, mas calculado sobre os **rankings** (posição ordenada) em vez dos valores; é **não-paramétrico**. Mede relação **monotônica** (sobe sempre ou desce sempre), mesmo sem ser proporcional.
- Exemplo do curso: `y = x**5` em x de −100 a 100: Pearson ≈ 0,82 (não perfeito, porque o crescimento não é proporcional), Spearman = 1,0 (ordem perfeita). Outro exemplo: Y vs Z com Pearson ≈ −0,14 e Spearman ≈ −0,53 (a ordem inversa existe, a proporção linear não).
- Chamadas: `spearmanr(x, y)` ou `df.corr('spearman')` (ou `method='spearman'`).
- Frase-guia do curso para **escolher**:
  - **Pearson**: faz sentido falar em proporção ("a cada X a mais, Y sobe tanto"), relação aproximadamente linear.
  - **Spearman**: só importa o *ranking* ("quem é mais rápido na natação também é na corrida"), ou relação curva mas sempre crescente/decrescente, ou dados com outliers e assimetria forte.
- **Kendall: não está no curso.** [extra] Também baseado em ranking (pares concordantes vs discordantes), `scipy.stats.kendalltau` / `df.corr('kendall')`. Mais estável com amostras pequenas e muitos empates; valores costumam sair menores que Spearman para os mesmos dados. Útil para poucos pontos (ex.: 12 meses, 15 assessores).

### Como distribuição e outliers afetam a correlação (nbs 12, 13, 15)
- **Subgrupos misturados escondem ou fabricam correlação.** No nb 12 o scatter experiência × salário parecia ter duas populações; separando em corte de US$ 300 mil, o grupo de salário menor mostrou correlação positiva (baixa) e o de salário maior, **praticamente zero**. Segmentar antes de concluir.
- **Outliers distorcem**: removê-los mudou a reta e o r (nb 15, África do Sul). Os poucos pontos distantes são o que mais "puxa" a reta. O curso diz que a regra de quando remover está fora do escopo: **mostre com e sem outliers**.
- Corte para visualizar (nb 12): filtrar salários > 1 milhão; depois `cutoff` a 300 mil. Os cortes foram escolhidos olhando o gráfico, não por regra.
- **Transformar escala**: usar log da variável assimétrica (ex.: `np.log(salário)`) deixa a relação mais legível e a correlação mais representativa (nb 13).
- **Correlação por segmento**: `df[['x','y','seg']].groupby('seg').corr().iloc[1::2, 0].sort_values(ascending=False)` devolve um r por segmento. Antes, `value_counts()` do segmento para garantir amostra decente em cada grupo. Visual: `sns.relplot(..., col='seg', col_wrap=3)` (devolve FacetGrid; não aceita `ax=`).
- O curso sugere que, removendo outliers, as correlações por país "provavelmente subiriam".

### Matriz de correlação e heatmap (nbs 11 e 14)
- `df.corr()` → matriz simétrica; diagonal = 1.
- `sns.heatmap(df.corr(), annot=True, cmap='RdBu', vmin=-1, vmax=1, square=True)`; fixar `vmin/vmax` em ±1 para as cores serem comparáveis; usar paleta divergente (azul/vermelho) para sinal.
- `mask=np.triu(df.corr())` esconde o triângulo redundante.
- Comparar lado a lado `corr('pearson')` e `corr('spearman')`: **diferença grande entre os dois = relação não-linear, outliers ou valores extremos**.
- `corr()` só funciona com colunas numéricas; selecionar antes. Para categorias, criar coluna 0/1 (ex.: `(df['Country']=='Brazil').astype(int)`), como no nb 13.

---

## 4. Regressão linear (nb 15 + apostila)

### Ideia
- Procura a **reta que minimiza a distância a todos os pontos**: `y = a·x + b`. Vira uma regra do tipo "a cada +1 em x, y sobe/desce `a` unidades". `a` = inclinação (slope); `b` = intercepto (valor de y quando x = 0).
- A correlação "deriva" da regressão: o r diz **quão fiel é a regra**. r ≈ ±1: regra aplicável; r ≈ 0: regra descartável.
- Observação do curso: a regressão sempre produz uma reta; **nem sempre faz sentido** usá-la. Olhar os dados primeiro.

### Ajuste com scipy
```python
from scipy.stats import linregress
res = linregress(x, y)              # x, y sem NaN
res.slope, res.intercept, res.rvalue   # também res.pvalue, res.stderr
```
O objeto já devolve o r de Pearson (`rvalue`).

### Gráfico
- Manual: calcular `y_reg = x_reg*slope + intercept` e sobrepor com `sns.lineplot` ao scatter.
- Rápido: `sns.regplot(data=df, x=, y=)`: desenha a reta e a **faixa sombreada do intervalo de confiança** (incerteza da reta). Desvantagem: não informa slope/intercepto/r; calcular no scipy.
- Variantes do `regplot`: `order=2` (polinômio), `logx=True` (log no eixo x; exige x > 0, o curso soma 0,01), `logistic=True` (para alvo 0/1; requer `statsmodels`, fora do escopo).

### Interpretação e limites (o que o curso diz)
- Outliers puxam a reta: ao filtrar salários > 200 mil na África do Sul, reta e r mudaram. Sempre conferir a sensibilidade.
- Correlação baixa = reta pouco informativa mesmo que o código rode.
- Reta só vale no intervalo observado; o curso desenha a reta de 0 a 50 anos, mas isso é só visual.

### Complementos [extra] (não estão no curso, necessários para analisar de verdade)
- **R² = r²** na regressão simples: parcela da variação de y explicada por x. r = 0,5 → R² = 0,25 (só 25%).
- **Resíduos** = y observado − y previsto. Devem parecer aleatórios em torno de 0. Padrão (curva, funil) = reta inadequada.
- **Projetar tendência**: usar o tempo como x (meses 1, 2, 3...). Com `res = linregress(t, y)`, previsão = `res.slope*t_futuro + res.intercept`. Projetar poucos períodos além do histórico, informar intervalo de confiança/erro, e avisar que sazonalidade (campanhas, 13º, fim de ano) não está na reta. Para séries com sazonalidade, considerar modelos próprios (decomposição, médias móveis).
- `statsmodels` dá o relatório completo (R², IC, valor-p, previsão com intervalo).

---

## 5. Snippets reutilizáveis

```python
# Perfil rápido da tabela
import pandas as pd, numpy as np, seaborn as sns, matplotlib.pyplot as plt
df.info()
nulos = (df.isna().mean().sort_values(ascending=False) * 100).round(2)
print(nulos[nulos > 0])
print(df.duplicated().sum(), df.nunique().sort_values())   # [extra]
df.select_dtypes('number').describe().round(2)
df['seg'].value_counts(normalize=True, dropna=False).round(3)
```

```python
# Distribuição de uma variável numérica + checagem de normalidade
col = 'premio_anual'
fig, ax = plt.subplots(figsize=(10, 5))
sns.histplot(df[col].dropna(), kde=True, stat='density', ax=ax)
from scipy.stats import norm
xs = np.linspace(df[col].min(), df[col].max(), 500)
ax.plot(xs, norm.pdf(xs, df[col].mean(), df[col].std()))
print('skew', df[col].skew(), 'curtose', df[col].kurtosis())
```

```python
# Comparar grupos (forma, não tamanho) e boxplot com tolerância maior a outliers
sns.histplot(data=df, x=col, hue='seg', stat='density', common_norm=False, kde=True)
sns.boxplot(data=df, x=col, y='seg', whis=3.0)
sns.violinplot(data=df, x='seg', y=col)
df.groupby('seg')[col].agg(['count', 'mean', 'median', 'std'])
```

```python
# Correlação: Pearson x Spearman (x Kendall [extra]) e heatmap
num = df[['a', 'b', 'c']].dropna()
from scipy.stats import pearsonr, spearmanr, kendalltau
r, p = pearsonr(num['a'], num['b'])
rho, p2 = spearmanr(num['a'], num['b'])
tau, p3 = kendalltau(num['a'], num['b'])
sns.heatmap(num.corr('spearman'), annot=True, cmap='RdBu', vmin=-1, vmax=1, square=True)
```

```python
# Correlação por segmento (um r por grupo), com tamanho da amostra
g = df.groupby('seg')[['x', 'y']]
tab = g.corr().iloc[0::2, -1].droplevel(1).rename('r').to_frame()
tab['n'] = df.groupby('seg').size()
print(tab.sort_values('r', ascending=False))
```

```python
# Regressão linear, gráfico e projeção de tendência [projeção é extra]
from scipy.stats import linregress
d = df[['t', 'y']].dropna()          # t = 1, 2, 3... (mês)
res = linregress(d['t'], d['y'])
print(f"y = {res.slope:.2f}*t + {res.intercept:.2f} | r={res.rvalue:.2f} | R2={res.rvalue**2:.2f} | p={res.pvalue:.3f}")
sns.regplot(data=d, x='t', y='y')
futuro = np.arange(d['t'].max() + 1, d['t'].max() + 4)
print(res.slope * futuro + res.intercept)
resid = d['y'] - (res.slope * d['t'] + res.intercept)   # plotar contra t: deve ser aleatório
```

```python
# statsmodels [extra]: relatório completo e previsão com intervalo
import statsmodels.api as sm
m = sm.OLS(d['y'], sm.add_constant(d['t'])).fit()
print(m.summary())
m.get_prediction(sm.add_constant(pd.Series(futuro, name='t'))).summary_frame(alpha=0.05)
```

---

## 6. Armadilhas e erros que o material alerta (e os que faltam)

Do curso:
1. **Correlação não é causa.** Exemplo do banheiro/renda (nb 11 e apostila).
2. **Pearson só vale para relação linear.** Dado crescente porém curvo dá r < 1; usar Spearman se interessa a ordem (nb 14).
3. **Outliers distorcem** média, correlação e reta de regressão (nbs 12 e 15). Visualizar e testar com e sem.
4. **Tukey (1,5×IQR) falha em dados assimétricos**: acusa outliers em excesso (nb 06). Ajustar `whis` com conhecimento do negócio.
5. **Bins mal escolhidos escondem a forma** (nb 07): para inteiros, `binwidth=1`.
6. **Contagem bruta engana ao comparar grupos de tamanhos diferentes**: usar `stat='density'` e `common_norm=False` (nb 08).
7. **Nulos**: medir o peso antes de descartar (`dropna=False`), e **não assumir que quem não respondeu é igual a quem respondeu** (nb 08). Decisão de remover/preencher deve ser explícita.
8. **Segmentar demais** divide a amostra e enfraquece cada grupo (nb 08); checar `value_counts` do segmento (nb 12).
9. **Subpopulações misturadas** (dois grupos no scatter) enganam o r geral; separar (nb 12).
10. **pairplot com muitas colunas** fica ilegível/lento; manter ≤ 5 (nb 13).
11. **Log exige valores > 0**; filtrar zeros antes (nbs 10 e 15).
12. **Dados declarados vêm arredondados** (picos em 5, 10, 15) (nb 07).
13. **`select_dtypes('string')` não pega texto** em pandas < 2 (é `object`); `'int'` e `'float'` não se misturam (nbs 04 e 05).
14. **Colunas de múltipla escolha** (valores separados por `;`) não são categorias; criar flags com `str.contains` (nb 09). Cuidado com `contains` pegar nome parcial (ex.: "Java" dentro de "JavaScript") [extra].
15. **Regressão nem sempre faz sentido**; olhar os dados antes de confiar na reta (apostila, considerações finais).
16. `regplot` com `logx` ou `logistic` exige dados positivos/ajustados; o curso soma 0,01, o que é um remendo.

Extras importantes [extra] para dados de negócio:
- **Correlação de séries temporais**: duas séries que crescem no tempo correlacionam por tendência comum (correlação espúria). Comparar variações (`pct_change`/diferença) ou tirar a tendência antes.
- **Amostra pequena**: r alto com poucos pontos pode ser acaso; olhar valor-p (`pearsonr` já devolve) e tamanho do n.
- **Não extrapolar** a reta muito além do intervalo observado.
- **Valor-p baixo não significa efeito relevante**: avaliar o tamanho do efeito (r, slope) e o sentido de negócio.
- Reportar sempre: n, método (Pearson/Spearman), se houve filtro de outliers/nulos e qual corte.

---

## 7. Roteiro rápido para uma pergunta de negócio (síntese)

1. `info()` / nulos / duplicados / `describe()` → a tabela é confiável?
2. Histograma + boxplot da métrica; skew; mediana vs média → forma e outliers; log se cauda longa.
3. Segmentar por categorias relevantes (poucas categorias, amostra suficiente); comparar com densidade.
4. Scatter das variáveis suspeitas; checar subgrupos e outliers.
5. Pearson e Spearman lado a lado; se divergem, investigar não-linearidade/outliers.
6. Regressão simples para quantificar ("cada +1 em x → +a em y"), com r, R² [extra] e gráfico com IC.
7. Para projetar: x = tempo, poucos períodos, com ressalvas de sazonalidade e incerteza [extra].
8. Escrever o insight em linguagem de negócio, separando **associação** de **causa**.
