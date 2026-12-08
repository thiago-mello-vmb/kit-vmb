# Notas C: Regressão e Machine Learning para análise de negócio

Fonte: Asimov Academy, cursos 06 (Fundamentos de IA/ML), 08 (Classificação e Regressão), 09 (Não Supervisionados), 10 (Árvores e Ensemble).
Público: analista de negócio com dados tabulares pequenos/médios (vendas, prêmio de seguro, conversão). Não é guia de engenharia de ML.
Legenda: **[curso]** = ensinado no material; **[extra]** = complemento nosso (não está nos materiais, mas é prática padrão e necessário para o uso de negócio).

---

## 0. Regra de ouro: qual ferramenta para qual pergunta

| Pergunta de negócio | Ferramenta | Seção |
|---|---|---|
| "O que está relacionado a quê?" | Correlação + gráficos, depois regressão linear (coeficientes) | 2 |
| "Quanto vamos vender/prêmio no próximo trimestre?" | Regressão (linear, polinomial, Ridge) ou árvore/floresta; com série temporal ver aviso em 8 | 2, 5 |
| "Qual lead/cliente tem mais chance de fechar/cancelar?" | Regressão logística (ou floresta) + precisão/recall | 3 |
| "Que tipos de cliente/assessor existem?" | KMeans (ou GMM) | 4 |
| "Quem está fora do padrão?" | GMM (densidade) ou resíduos do modelo | 4 |
| "O que mais pesa no resultado?" | Floresta + feature importance (com ressalvas) ou coeficientes da linear | 5 |

Supervisionado = tem coluna-alvo conhecida (regressão: número; classificação: categoria). Não supervisionado = sem alvo, procura estrutura [curso 06]. Quase todo problema cai em um desses dois lados.

---

## 1. Checklist de um projeto de ML (curso 06, "checklist" em 8 etapas, condensado)

1. **Problema e quadro geral.** Objetivo em termos de negócio; como o resultado será usado; qual a solução atual (planilha, feeling); supervisionado ou não; **qual métrica e qual desempenho mínimo bastam** para o objetivo; como um humano resolveria à mão; listar e checar suposições.
2. **Obter os dados.** Listar o que precisa e quanto; onde estão; checar obrigação legal/autorização (LGPD no caso da VMB); anonimizar informação sensível; conferir tipo (série temporal? amostra? por cliente?). **Separar o conjunto de teste agora e não olhar mais.**
3. **Explorar.** Trabalhar numa cópia. Para cada coluna: tipo, % de ausentes, ruído/outliers, utilidade, distribuição. Identificar o alvo, visualizar, estudar correlações, anotar transformações promissoras, perguntar a quem conhece o negócio.
4. **Preparar.** Limpar (corrigir/remover outliers, tratar ausentes por zero/média/mediana ou eliminar linha), selecionar colunas úteis, criar features (log, x², agregações, decompor data), **padronizar/normalizar escalas**. Tudo em funções reutilizáveis (para aplicar igual no teste e em dados novos).
5. **Testar muitos modelos com parâmetros padrão** (linear, árvore, floresta...), comparar por **validação cruzada** (média e desvio da métrica), olhar as variáveis mais relevantes e os **tipos de erro** (que informação um humano usaria para não errar?). Ficar com 3-5 candidatos.
6. **Ajustar.** Hiperparâmetros por validação cruzada (busca aleatória é preferível à em grade quando há muitas opções); testar ensemble; **só no fim, medir uma vez no conjunto de teste**. Aviso do curso: não ajustar o modelo depois de ver o erro de teste, senão você está ajustando ao teste.
7. **Apresentar.** Quadro geral primeiro; por que atende o objetivo de negócio; o que funcionou e o que não; **suposições e limitações**; achados em frases fáceis de lembrar ("a renda é o fator nº 1 do preço").
8. **Produção/monitoramento.** Modelos "apodrecem" quando os dados mudam: reavaliar periodicamente, monitorar qualidade das entradas, retreinar.

Versão enxuta para o dia a dia: pergunta de negócio > dados limpos > baseline simples > modelo > validação honesta > conclusão com limites.

Problemas clássicos do ML [curso 06, cap. 07]: dados insuficientes, não representativos, de baixa qualidade ("trash in, trash out"), variáveis irrelevantes, overfitting e underfitting.

---

## 2. Regressão (projeção/previsão de valores)

### 2.1 Regressão linear
- Modelo: y = b0 + b1·x1 + b2·x2 ... O `coef_` diz quanto y muda por 1 unidade de x, **mantendo as demais constantes** [curso 08, projeto e-commerce: tempo de membro +61, app +38,6, site +0,2 em gasto anual, por unidade].
- Uso duplo: (a) prever; (b) **explicar** (comparar coeficientes). Para comparar coeficientes entre variáveis de unidades diferentes, padronizar antes [extra]; no exemplo do curso as unidades eram parecidas (minutos/anos).
- Coeficiente é associação, não causa. O próprio exemplo do curso conclui "fidelizar" por ser a variável de maior efeito, mas isso é hipótese a testar.
- Resolução: equação normal (fórmula fechada, boa em poucos dados/colunas) ou gradient descent (iterativo; taxa de aprendizado eta: pequena demais = lento, grande demais = diverge) [curso 08, treinando-modelos]. Em sklearn `LinearRegression` já resolve; o analista não precisa implementar.
- Checar **resíduos** (real - previsto): histograma aproximadamente simétrico em torno de zero; padrão nos resíduos = modelo está perdendo algo [curso 08].

### 2.2 Regressão polinomial
- Quando a relação é curva (ex.: prêmio vs. idade, rendimento decrescente de esforço). Cria x², x³ com `PolynomialFeatures` e roda a linear em cima [curso 08, cap. 17].
- Risco central: grau alto = overfitting (o curso mostra grau 300 serpenteando entre os pontos). Começar com grau 2; subir só se a validação cruzada melhorar.
- Fora da faixa dos dados, polinômio explode: **nunca extrapolar** com ele (ver 8).

### 2.3 Viés x variância (curso 08, cap. 18)
- **Viés alto (underfitting):** modelo simples demais, erra de forma sistemática, ruim no treino **e** no teste.
- **Variância alta (overfitting):** modelo complexo demais, decora ruído, ótimo no treino e ruim no teste.
- Diagnóstico prático: comparar erro de treino x erro de validação. Treino bom e validação ruim = variância (simplificar, regularizar, mais dados). Ambos ruins = viés (mais variáveis, termo polinomial, modelo mais flexível).
- Objetivo: a complexidade que minimiza o erro em dados **novos**, não nos históricos.

### 2.4 Ridge (regularização) (curso 08, cap. 19-20)
- Custo = MSE + alpha · soma(coef²). Penaliza coeficientes grandes e estabiliza o modelo.
- alpha = 0: sem regularização; alpha pequeno: suave; alpha grande: modelo quase plano/simples.
- Útil quando há muitas variáveis, variáveis correlacionadas entre si (ex.: receita, PL, nº de contas) ou polinômio de grau alto e poucos dados.
- **Escalar as variáveis antes** (Ridge é sensível à escala) [extra, prática padrão]. Escolher alpha por validação cruzada (`RidgeCV`) [extra].

### 2.5 Treino/teste e validação cruzada
- `train_test_split` (curso usa 70/30 ou 67/33, `random_state` fixo para reprodutibilidade): treina em uma parte, mede na outra, que o modelo nunca viu.
- **Erro no treino não vale nada** como medida de qualidade: no curso de imóveis, a árvore teve erro de treino ~0 e na validação cruzada ficou muito pior [curso 06, notebook imobiliário].
- **Validação cruzada k-fold** (`cross_val_score`, cv=5 ou 10): divide o treino em k partes, treina k vezes; olhar **média e desvio** do erro. Desvio alto = resultado instável (típico de amostra pequena).
- Fluxo do curso: treino > CV para comparar modelos > GridSearch/ajuste > **teste uma única vez** no final.
- Dados de série temporal (vendas mês a mês): split aleatório vaza futuro para o passado. Usar corte por data / `TimeSeriesSplit` [extra].

### 2.6 Métricas de regressão (curso 08, notebook de métricas)
| Métrica | O que é | Leitura |
|---|---|---|
| **MAE** | média do erro absoluto | o mais fácil: "erramos em média R$ X". Resiste a valores extremos |
| **MSE** | média do erro ao quadrado | pune erros grandes; unidade ao quadrado (difícil de comunicar) |
| **RMSE** | raiz do MSE | mesma unidade de y; sempre >= MAE. RMSE muito maior que MAE = há alguns erros grandes |
| **R²** [extra, também no curso 08 como "variância explicada"] | fração da variância de y explicada | 0 = não melhor que prever a média; 1 = perfeito; pode ser negativo no teste. Alto no treino e baixo no teste = overfitting |
| **MAPE** [extra; não aparece nos materiais] | erro percentual médio | bom para falar com gestor ("erro de ~8%"); explode se y perto de zero |

Como escolher: MAE para explicar ao gestor; RMSE se erros grandes são especialmente caros; sempre **relacionar o erro à escala do negócio** (RMSE de R$ 5 mil é ótimo para prêmio anual de R$ 200 mil e péssimo para ticket de R$ 3 mil) e **comparar com um baseline** (prever a média ou "igual ao mês passado").

### 2.7 Como comparar modelos
1. Mesmo split/mesmos folds para todos. 2. Métrica de CV (média ± desvio) de cada um. 3. Baseline ingênuo na tabela. 4. Escolher o mais simples entre os que empatam (considerando o desvio). 5. Olhar os maiores erros caso a caso (quais clientes/meses o modelo erra e por quê). 6. Só o vencedor vai ao teste final. [curso 06 checklist + curso 08]

---

## 3. Classificação (o essencial para conversão/propensão)

### 3.1 Regressão logística (curso 08, cap. 21-23 e projeto de publicidade)
- Prevê **probabilidade** de um evento sim/não (fechou/não fechou, cancelou/não cancelou, clicou/não clicou). Saída em 0-1; classe = probabilidade acima de um limiar (padrão 0,5).
- Projeto do curso: prever clique em anúncio com tempo no site, idade, renda da área, uso de internet, sexo; avaliado com `classification_report`.
- Coeficientes indicam direção e força relativa (em log-odds; padronizar variáveis para comparar). Bom como modelo de **propensão de lead** e para explicar fatores.
- Softmax/entropia cruzada (cap. 24-28) é a extensão a mais de 2 classes. Raramente necessário em análise de negócio comum.

### 3.2 Métricas de classificação (curso 08, cap. 05-07)
- **Acurácia** = acertos / total. **Enganosa com classes desbalanceadas**: o curso mostra um modelo "sempre não" com 89-99% de acurácia e zero utilidade. Sempre comparar com o baseline "classe majoritária".
- **Matriz de confusão:** VN, FP, FN, VP. Linhas = real, colunas = previsto (convenção sklearn).
- **Precisão** = VP/(VP+FP): "dos que o modelo marcou como positivos, quantos eram?". Priorizar quando abordar um falso positivo custa caro (time comercial gastando tempo em lead frio).
- **Recall** = VP/(VP+FN): "dos positivos reais, quantos o modelo achou?". Priorizar quando perder um positivo custa caro (cliente que vai cancelar e passou batido).
- **F1** = média harmônica de precisão e recall (no `classification_report`).
- Mover o limiar troca precisão por recall: limiar alto = mais precisão, menos recall [curso 08, desafio].
- **ROC-AUC** [extra; não aparece nos trechos lidos]: mede quão bem o modelo ordena positivos acima de negativos, sem depender do limiar (0,5 = acaso; 1 = perfeito). Bom para comparar modelos de propensão e para ranquear leads.
- Escolha de métrica pelo custo do erro do negócio, não pelo número mais bonito.

### 3.3 Desbalanceamento (conversão típica de 5-10%)
- Usar precisão/recall/F1/AUC, nunca só acurácia; `class_weight="balanced"` na logística/floresta [extra]; `stratify=y` no split para manter a proporção [extra].
- Poucos positivos (dezenas) = métricas muito instáveis; reportar com ressalva.

---

## 4. Segmentação e anomalias (curso 09)

### 4.1 KMeans
- Agrupa linhas em k grupos por proximidade (distância ao centróide). Não precisa de alvo [curso 09].
- **Escalar as variáveis (StandardScaler) antes** [extra, mas indispensável]: sem isso, a coluna de maior unidade (R$ de patrimônio) domina e as outras (idade, nº de apólices) são ignoradas. O notebook do curso usou as faculdades sem escalar; em dados reais, escalar.
- Variáveis categóricas: transformar em dummies ou deixar de fora; KMeans trabalha melhor com numéricas.
- **Escolher k:** método do cotovelo: rodar k = 2..10, plotar `inertia_` (soma das distâncias internas) e procurar o ponto onde a queda desacelera [curso 09]. Inertia sempre cai com mais k, então o cotovelo é julgamento, não regra. Complementar com **silhouette score** [extra] e, principalmente, **utilidade de negócio** (k que gere grupos que dá para nomear e tratar diferente; em geral 3-6).
- Rodar com `n_init` alto/`random_state` fixo: o resultado varia com a inicialização (o curso mostra o KMeans dando agrupamentos diferentes em execuções repetidas) [curso 09].
- **Interpretar:** olhar a média (ou mediana) de cada variável por cluster, tamanho de cada grupo, e dar nomes ("alta renda concentrada com filhos", "jovens sem seguro"). Cluster sem história de negócio não serve.
- **Limitações [curso 09 "problemas do KMeans"]:** assume grupos redondos e de tamanho parecido; sensível a outliers e à escala; precisa definir k; não prova que os grupos "existem", só particiona.
- Avaliação sem rótulos: não há "acurácia". O curso só avaliou porque tinha o rótulo Private/Public (aprendizado didático). Na prática: estabilidade entre execuções, silhouette, e se os grupos diferem em uma métrica de resultado que **não** entrou no agrupamento (ex.: conversão, ticket).

### 4.2 GMM (Gaussian Mixture)
- Agrupamento "suave": cada ponto tem probabilidade de pertencer a cada grupo; os grupos podem ser **elípticos e de tamanhos diferentes** (supera o KMeans quando os grupos não são redondos) [curso 09].
- `GaussianMixture(n_components=k)`; atributos `weights_` (peso de cada grupo), `means_`, `covariances_`; `predict_proba` para probabilidades. Escolher k pelo BIC/AIC [extra].
- Também **gera amostras sintéticas** (`sample`), útil em simulação.

### 4.3 Detecção de anomalias com GMM
- `score_samples` dá a densidade de cada ponto; marcar como anômalos os que ficam abaixo de um percentil (o curso usa os 10% menos densos) [curso 09].
- Uso: transações ou apólices atípicas, assessor com perfil fora do normal, erro de cadastro. **Anomalia = "diferente", não "errado"**: revisar caso a caso.
- O percentil define quantos serão marcados por construção; não é uma probabilidade de fraude.

---

## 5. Árvores e Random Forest (curso 10)

### 5.1 Árvore de decisão
- Faz perguntas sim/não sobre as variáveis, dividindo os dados em grupos cada vez mais homogêneos. Classificação usa **Gini** (impureza: 0 = grupo puro, 0,5 = mistura 50/50) [curso 10]; regressão usa erro quadrático e prevê a média da folha.
- Vantagens: **fácil de explicar e visualizar** (`plot_tree`), não precisa escalar, pega não linearidade e interações, aceita variáveis em escalas diferentes.
- **Desvantagem forte: overfitting.** Árvore sem limite decora o treino (o curso compara max_depth=2 x 50). Controle: `max_depth` (3-6), `min_samples_leaf` (ex. 5-20, mais em dados pequenos), `min_samples_split`, `max_leaf_nodes` [curso 10, cap. 06].
- Árvore de regressão prevê "degraus": **não extrapola** (fora da faixa vista, repete o último valor).

### 5.2 Ensemble: voting, bagging, Random Forest
- Ideia: combinar muitos modelos fracos reduz a variância (média de n modelos instáveis é mais estável) [curso 10, cap. 09-12].
- **Bagging:** várias árvores, cada uma em uma amostra com reposição (bootstrap); média/votação.
- **Random Forest:** bagging + cada divisão só considera um subconjunto aleatório de variáveis. É o "modelo padrão forte" para dado tabular: pouco ajuste, aguenta dado ruidoso, lida com não linearidade.
- Hiperparâmetros úteis: `n_estimators` (200-500, mais não prejudica), `max_depth`/`max_leaf_nodes`/`min_samples_leaf` para controlar overfitting, `max_features`.
- Compare sempre com um modelo linear simples: se a floresta mal supera a linear, fique com a linear (mais explicável).
- O curso (checklist) recomenda ainda preferir, no final, modelos que cometem erros de tipos diferentes para combinar.

### 5.3 Feature importance como análise de drivers (curso 10, cap. 13)
- `feature_importances_` da floresta: quanto cada variável contribui para reduzir impureza/erro. Serve para **ranquear o que mais pesa** no resultado e para triar variáveis.
- **Limitações (o próprio curso lista):**
  1. **Não mostra a direção** do efeito (mais X aumenta ou diminui Y?) nem a forma. Complementar com gráfico de Y por faixa de X ou coeficiente linear.
  2. **Variáveis correlacionadas dividem a importância** entre si: duas variáveis quase iguais parecem ambas "menos importantes".
  3. Variáveis com muitas categorias/valores distintos (ex.: ID, valor contínuo) tendem a ser superestimadas.
  4. **Não é causalidade.**
- **Alternativa mais confiável: permutation importance** (`sklearn.inspection.permutation_importance`, medida em dados de teste): embaralha uma coluna e vê quanto o erro piora. O curso a apresenta como mais confiável.
- Comparar com a correlação simples com o alvo (o curso faz isso) para ver se concorda; divergência é pista de interação ou de correlação entre variáveis.

### 5.4 Exemplo de crédito (curso 10, projeto Lending Club)
Floresta vs. árvore para prever `not.fully.paid` com FICO, taxa, renda, etc. Lição: dado desbalanceado (poucos inadimplentes) faz a acurácia parecer boa; olhar recall da classe minoritária. Análogo a prever cancelamento/inadimplência de apólice.

---

## 6. Snippets scikit-learn (código próprio, prontos para adaptar)

```python
# --- Split e baseline ---
import numpy as np, pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.dummy import DummyRegressor
X = df[["idade","renda","n_apolices"]]; y = df["premio"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
print("baseline MAE:", -cross_val_score(DummyRegressor(), Xtr, ytr, cv=5,
      scoring="neg_mean_absolute_error").mean())
```

```python
# --- Comparar modelos por validação cruzada (média ± desvio) ---
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
modelos = {
 "linear": make_pipeline(StandardScaler(), LinearRegression()),
 "poly2+ridge": make_pipeline(PolynomialFeatures(2), StandardScaler(), Ridge(alpha=1.0)),
 "floresta": RandomForestRegressor(n_estimators=300, min_samples_leaf=5, random_state=0),
}
for nome, m in modelos.items():
    s = -cross_val_score(m, Xtr, ytr, cv=5, scoring="neg_root_mean_squared_error")
    print(f"{nome}: RMSE {s.mean():.0f} ± {s.std():.0f}")
```

```python
# --- Avaliação final única no teste ---
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
m = modelos["linear"].fit(Xtr, ytr); p = m.predict(Xte)
print(mean_absolute_error(yte,p), np.sqrt(mean_squared_error(yte,p)), r2_score(yte,p))
print("MAPE %:", (abs((yte-p)/yte)).mean()*100)   # só se y não tem zeros
```

```python
# --- Ridge com alpha escolhido por CV ---
from sklearn.linear_model import RidgeCV
r = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3,3,13))).fit(Xtr,ytr)
```

```python
# --- Propensão (logística) com desbalanceamento ---
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
Xtr,Xte,ytr,yte = train_test_split(X, y_bin, test_size=.25, stratify=y_bin, random_state=42)
clf = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000)).fit(Xtr,ytr)
proba = clf.predict_proba(Xte)[:,1]
print(classification_report(yte, proba>0.5)); print("AUC", roc_auc_score(yte, proba))
print(confusion_matrix(yte, proba>0.5))
```

```python
# --- KMeans: escalar, cotovelo, perfil dos clusters ---
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
Z = StandardScaler().fit_transform(df[cols])
for k in range(2,9):
    km = KMeans(k, n_init=10, random_state=0).fit(Z)
    print(k, round(km.inertia_), round(silhouette_score(Z, km.labels_),3))
km = KMeans(4, n_init=10, random_state=0).fit(Z)
df["cluster"] = km.labels_
print(df.groupby("cluster")[cols].mean().round(1), df["cluster"].value_counts())
```

```python
# --- GMM e anomalias (10% menos prováveis) ---
from sklearn.mixture import GaussianMixture
gm = GaussianMixture(n_components=3, random_state=0).fit(Z)
dens = gm.score_samples(Z)
df["anomalia"] = dens < np.percentile(dens, 10)
```

```python
# --- Floresta: importância e permutação ---
from sklearn.inspection import permutation_importance
rf = RandomForestRegressor(300, min_samples_leaf=5, random_state=0).fit(Xtr,ytr)
imp = pd.Series(rf.feature_importances_, X.columns).sort_values()
perm = permutation_importance(rf, Xte, yte, n_repeats=20, random_state=0)
print(pd.Series(perm.importances_mean, X.columns).sort_values())
```

```python
# --- Árvore pequena e explicável ---
from sklearn.tree import DecisionTreeClassifier, export_text
t = DecisionTreeClassifier(max_depth=3, min_samples_leaf=20).fit(Xtr, ytr)
print(export_text(t, feature_names=list(X.columns)))
```

```python
# --- Série temporal: validação respeitando o tempo ---
from sklearn.model_selection import TimeSeriesSplit
cross_val_score(modelo, X, y, cv=TimeSeriesSplit(5), scoring="neg_mean_absolute_error")
```

---

## 7. Fluxo recomendado para uma pergunta de negócio (síntese)

1. Definir a decisão que o número vai apoiar e o erro tolerável.
2. Ver os dados (distribuições, ausentes, outliers, correlações); decidir o que vira alvo.
3. Baseline (média, mês anterior, classe majoritária).
4. Linear/logística (explicável) vs. floresta (flexível); polinomial/Ridge se a curva ou a colinearidade pedirem.
5. CV para escolher; teste uma vez; olhar resíduos e maiores erros.
6. Traduzir: faixa de erro em R$ ou %, principais fatores com ressalvas, limites de uso.
7. Registrar premissas e data; reavaliar quando o cenário mudar (Selic, regras de seguro, mudança de equipe).

---

## 8. Armadilhas e o que dizer a um gestor não técnico

### Armadilhas
- **Vazamento de dados (data leakage):** usar como variável algo que só se sabe depois do evento (ex.: "data de cancelamento" para prever cancelamento; data de emissão da apólice para prever fechamento) ou ajustar escala/imputação/seleção usando o conjunto inteiro antes do split. Sintoma: desempenho bom demais. Regra do curso: **teste separado no início e intocado** [curso 06]. Usar `Pipeline` para que o pré-processamento seja ajustado só no treino [extra].
- **Overfitting:** erro de treino muito menor que o de CV/teste. Tratar com simplificação, Ridge, limites nas árvores, mais dados.
- **Extrapolação:** modelos aprendem a faixa que viram. Polinômios explodem; árvores/florestas travam no último patamar; mesmo a linear assume tendência constante. Previsão fora da faixa histórica (ex.: um ano com volume 2x o já visto) é chute apresentado como número.
- **Amostra pequena:** dezenas de linhas = CV muito instável (desvio alto), clusters e importâncias mudam a cada rodada, poucos positivos tornam recall/precisão voláteis. Preferir modelos simples, poucas variáveis, e comunicar intervalo, não ponto. [curso 06: dados insuficientes e não representativos]
- **Dados não representativos:** treinar com clientes de um perfil/período e aplicar a outro (ex.: pós-pandemia vs. antes).
- **Correlação x causalidade;** coeficiente e importância descrevem o histórico, não o efeito de uma ação futura.
- **Variáveis correlacionadas** embaralham coeficientes (sinais invertidos, valores instáveis) e importâncias; Ridge ou remover uma delas.
- **Outliers** puxam linear e KMeans; decidir conscientemente (o curso corrige um dado impossível, graduação >100%).
- **Escolher k/modelo olhando o teste** = vazar o teste. Usar CV.
- **Tabela de métricas sem baseline** engana; acurácia em desbalanceado engana.
- **Modelo apodrece** [curso 06]: reavaliar com dado novo.

### O que dizer a um gestor (modelo de fala)
- "O modelo é um resumo do passado. Funciona enquanto o futuro se parecer com ele."
- "Em dados que ele não viu, erra em média X (R$ ou %). Isso é [bom/aceitável/ruim] para a decisão Y." Sempre traduzir o erro para a unidade do negócio.
- "Ele compara com [baseline simples] e melhora Z%." Se não melhora, dizer.
- "Mostra o que anda junto com o resultado; não prova que mexer em X muda Y."
- "Com N registros, o número é uma faixa, não um ponto: entre A e B."
- "Não use fora de [faixa de dados observada]."
- "Os grupos de clientes são uma forma útil de organizar a carteira, não categorias naturais."
- "Vamos rechecar em [prazo] com dados novos."
- Apresentar: conclusão primeiro, depois método em uma linha, depois limites e suposições (etapa 7 do checklist do curso).
