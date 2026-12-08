# Notas A: Estatística para iniciantes (curso 03) e Relatório profissional (curso 04)

Fontes: Apostila "Estatística para iniciantes" (Asimov), notebook `Material_Estatistica_para_iniciantes.ipynb` (é um esqueleto: só títulos, teoria e comentários, sem código; o código está só na apostila), `Modelo de relatório.pdf` e `Notebook_Relatório_de_Análise_de_Dados.ipynb` (curso 04, código completo).
Convenção: **[curso]** = ensinado nos materiais; **[complemento]** = prática padrão que o curso NÃO traz, acrescentada para o analista (conferir antes de tratar como regra do curso).
Lacunas do curso 03: não ensina fórmula de tamanho de amostra (só tipos de amostragem), não mostra código de IC, não cobre Wilcoxon/pareados em código, nem correlação, regressão ou séries temporais (isso fica para outros cursos).

## 1. Regras de decisão

### 1.1 Tipo de variável (define tudo o que vem depois)
- Quantitativa discreta (contagem, inteiros) vs contínua (medida; pode vir arredondada para inteiro e continua contínua, ex.: potência).
- Qualitativa nominal (sem ordem) vs ordinal (a ordem tem de estar na definição da variável, não na opinião do analista).
- Média/mediana só fazem sentido em quantitativas; para categórica use moda e frequências. [curso 03, cap. 04 e 08]

### 1.2 Tendência central
- Distribuição simétrica e sem outliers: **média**. Assimétrica ou com outliers: **mediana** (resiste a extremos). Categórica: **moda**. Olhe sempre mais de uma; média muito diferente da mediana já denuncia assimetria/outlier. [cap. 08]
- Em dados da VMB: prêmio, patrimônio, ticket e renda quase sempre têm cauda à direita, então reporte mediana junto com a média. [complemento]

### 1.3 Dispersão
- Amplitude (max-min): só olhada inicial, depende de dois pontos extremos.
- Variância (unidade ao quadrado) e **desvio padrão** (mesma unidade, o mais usado). Amostra: divisor n-1 (`statistics.variance/stdev`, `ddof=1` no pandas); população: n (`pvariance/pstdev`). [cap. 09]
- **CV = DP / média (x100 se em %)**: use para comparar variabilidade entre variáveis de escalas/unidades diferentes ou entre grupos com médias muito distintas (ex.: CV do prêmio por produto). O curso não dá limiares numéricos de CV. [cap. 11] [complemento: regra de bolso comum, CV < 15% baixa, 15-30% média, > 30% alta; sem sentido se a média está perto de zero]
- **Quartis/IQR** (IQR = Q3-Q1): dispersão dos 50% centrais, resistente a extremos. **Outlier pelo boxplot**: abaixo de Q1 - 1,5 x IQR ou acima de Q3 + 1,5 x IQR. Boxplot mostra Q1, mediana, Q3, limites e outliers e entrega assimetria de relance. [cap. 12]

### 1.4 Forma da distribuição
- **Assimetria (skewness, Fisher g1)**: 0 simétrica; > 0 cauda à direita (renda, preços); < 0 cauda à esquerda. O curso considera **-1 a +1 como assimetria leve/aceitável**. No relatório 04 usam: "baixa assimetria" para decidir t de Welch, e "assimetria moderada" para o ANOVA de Welch (não definem a faixa moderada; [complemento] 0,5-1 moderada, > 1 forte é a convenção usual).
- **Curtose (excesso, Fisher; normal = 0)**: g2 = 0 mesocúrtica; g2 > 0 leptocúrtica (caudas pesadas, mais extremos/outliers); g2 < 0 platicúrtica (caudas leves). Sem limiares numéricos no curso. Em `scipy.stats.kurtosis` use `fisher=True` (padrão).
- Média = mediana = moda indica simetria. [cap. 13-14]

### 1.5 Normal, Z e TCL
- Normal: simétrica, unimodal, média=mediana=moda, área 1, pontos de inflexão em ±1 DP. Regra empírica **68-95-99,7%** para ±1, ±2, ±3 DP.
- Z = (x - média)/DP: quantos DPs o valor está da média; serve para comparar variáveis em escalas diferentes e achar anomalias (|Z| > ~2-3 [complemento]). `stats.zscore(x)`; probabilidade acumulada `stats.norm.cdf(z)`.
- **TCL**: a distribuição das médias amostrais tende à normal mesmo que os dados não sejam normais, se a amostra for aleatória, independente e com **n >= 30** (aproximado, depende da forma). É isso que justifica usar t/ANOVA e IC em amostras grandes de dados assimétricos. [cap. 17]

### 1.6 Erro-padrão e intervalo de confiança
- **EP = DP/raiz(n)**: incerteza da média amostral; cai com o aumento de n. `scipy.stats.sem(x)`. EP pequeno = média estimada com precisão. Não confundir DP (variação dos dados) com EP (variação da média). [cap. 10]
- **IC**: faixa plausível do parâmetro populacional. Níveis usuais **95% e 99%**. Interpretação correta: repetindo a amostragem muitas vezes, 95% dos intervalos construídos conteriam o parâmetro. Valores críticos z bilateral: **1,96 (95%)**; ~2,58 (99%) [complemento]. [cap. 06, 19]
- O relatório 04 reporta o IC 95% da **diferença de médias** (ex.: satisfação ativos vs cancelados, diferença entre 2,27 e 2,52 pontos), que vem do `pg.ttest` (coluna `CI95%`). IC da diferença que não contém zero = diferença significativa a 5%, e dá a magnitude com margem de erro. É melhor que só dar o p.
- [complemento] IC da média via t: `stats.t.interval(0.95, df=n-1, loc=x.mean(), scale=stats.sem(x))`.

### 1.7 Amostragem e tamanho de amostra
- Amostra tem de ser representativa e não tendenciosa; má amostragem compromete tudo (viés não se corrige com estatística).
- **Probabilísticas** (chance conhecida, permitem inferência rigorosa): aleatória simples, sistemática (1 a cada k), **estratificada** (sorteio dentro de estratos/grupos homogêneos, garante que cada grupo relevante apareça), por conglomerados (sorteia grupos inteiros).
- **Não probabilísticas** (maior risco de viés): conveniência, intencional, por cotas. [cap. 18]
- O curso não traz cálculo de tamanho amostral. [complemento] Para média: n = (z x DP / E)^2, com E = margem de erro tolerada; para proporção: n = z^2 x p(1-p)/E^2, usando p = 0,5 sem informação prévia (95%, E = 5% dá ~385; aplicar correção de população finita se n/N > 5%). Para planejar teste: definir efeito mínimo de interesse (d), alfa 0,05, poder 0,8 e usar `pg.power_ttest` ou `statsmodels.stats.power`.
- Na VMB, a base de clientes costuma ser a população inteira (censo), então "inferência" vale mais para comparar grupos e períodos (tratando os dados como amostra de um processo) do que para estimar a população.

### 1.8 Significância, p-valor e erros
- **H0** = sem efeito/diferença; **H1** = há efeito. Teste **bicaudal** (qualquer direção; padrão) vs **unicaudal** (só uma direção declarada antes).
- **alfa = 0,05** (padrão). **p < alfa: rejeita H0** (evidência de diferença). **p >= alfa: não rejeita H0**, o que NÃO prova que H0 é verdadeira, só que não há evidência suficiente.
- p-valor = probabilidade de resultado tão extremo ou mais, supondo H0 verdadeira. Não é a probabilidade de H0 ser verdadeira. [cap. 19-20]
- Erro tipo I (alfa) = falso positivo; erro tipo II (beta) = falso negativo; **poder = 1 - beta**. Amostra pequena = pouco poder (pode esconder efeito real).

### 1.9 Como escolher o teste (fluxo prático)
1. Quantos grupos? 1 amostra vs valor de referência / 2 grupos / 3 ou mais.
2. Pareado (mesmas unidades medidas duas vezes, antes/depois) ou independente (indivíduos diferentes)?
3. Checar pressupostos: **normalidade por grupo (Shapiro-Wilk)**, **homogeneidade de variâncias (Levene)**, independência das observações, variável quantitativa. Também por gráfico (histograma/KDE/boxplot) e skew/curtose; n grande (TCL) relaxa a normalidade.
4. Escolher:

| Situação | Paramétrico (normal) | Não paramétrico |
|---|---|---|
| 1 amostra vs referência | Z (só se mu e sigma populacionais conhecidos, raro) ou **t 1 amostra** | [complemento] Wilcoxon 1 amostra |
| 2 independentes, variâncias iguais | **t de Student** (`equal_var=True`) | **Mann-Whitney** |
| 2 independentes, variâncias diferentes | **t de Welch** (`equal_var=False`) | Mann-Whitney |
| 2 pareadas | t pareado (`paired=True`) | [complemento] Wilcoxon pareado |
| 3+ independentes, variâncias iguais | **ANOVA one-way** + post hoc **Tukey** | **Kruskal-Wallis** + post hoc **Dunn** |
| 3+ independentes, variâncias diferentes | **ANOVA de Welch** + post hoc **Games-Howell** | Kruskal-Wallis + Dunn |

- Nunca fazer vários testes t para comparar 3+ grupos (infla o erro tipo I); usar ANOVA/Kruskal e só então o post hoc, e **só se o teste global for significativo**.
- Mann-Whitney e Kruskal trabalham com postos (rankings); são a saída quando normalidade ou variância falham em amostras pequenas. O curso 03 chama a hipótese de "diferença entre médias"; tecnicamente comparam distribuições/postos (mediana), cuidado na redação. [complemento]
- **Regra do relatório 04 (a mais útil na prática)**: com n grande e assimetria baixa/moderada (TCL ok), mas **Levene violado**, vá de **t de Welch** (2 grupos) ou **ANOVA de Welch + Games-Howell** (3+). Welch é seguro mesmo com variâncias iguais, então `correction="auto"` do pingouin resolve. O Shapiro costuma rejeitar em amostras enormes (n=thousands) por qualquer desvio pequeno; por isso usam skew/curtose e gráficos para julgar a normalidade e não só o p do Shapiro. No código do curso o Shapiro só é rodado se n >= 30 por grupo.

### 1.10 Tamanho de efeito (sempre junto do p)
- p diz **se** existe diferença; tamanho de efeito diz **o quanto importa**. Com n enorme, diferença minúscula dá p < 0,001; com n pequeno, diferença grande pode não passar de 0,05. Reporte os dois.
- **d de Cohen** (2 médias; (x1-x2)/DP combinado): **0,2 pequeno, 0,5 médio, 0,8+ grande**. Referências gerais, não cortes rígidos. No relatório: d = 0,46 (vitalício vs anual, médio) e d = 1,08 (vitalício vs individual, "elevado"). No pingouin sai com `effsize="cohen"` no `pairwise_gameshowell` e no `pg.ttest` (coluna `cohen-d`).
- **Eta quadrado (eta²)** (ANOVA; fração da variância explicada pelo fator): a apostila cita **< 0,01 pequeno, 0,02-0,06 moderado, >= 0,14 grande** (as faixas têm buracos: 0,01-0,02 e 0,06-0,14; [complemento] convenção usual 0,01 / 0,06 / 0,14 = pequeno / médio / grande). No pingouin: `pg.welch_anova` não dá eta², mas `pg.anova(..., detailed=True)` traz `np2` (eta² parcial).
- Interpretar sempre no contexto de negócio (diferença de 22-25 pontos percentuais na taxa de aprovação é o que o gestor entende; d é só o selo de magnitude).

## 2. Bibliotecas e snippets reutilizáveis

No Python do kit, pingouin, scipy, seaborn, matplotlib e pandas já vêm instalados. `statannotations` e `scikit-posthocs` não vêm: peça o OK da pessoa antes de instalar.

```python
import pandas as pd, numpy as np
import scipy.stats as stats
import pingouin as pg
import seaborn as sns, matplotlib.pyplot as plt
dados = pd.read_csv("arquivo.csv"); dados.sample(10)   # inspeção inicial; tb .info(), .describe()
```

**Descritivas completas:** no kit, `descritiva(s)` dá n, média, mediana, desvio, CV, assimetria, curtose e quartis de uma coluna, e `ficha_por_grupo(df, grupo, valor)` dá, por grupo, n, soma, participação, média, mediana, moda, desvio, CV e assimetria. Sempre compare os grupos, não só o geral.

**Medidas avulsas**
```python
x = dados["col"]
x.mean(); x.median(); x.mode()
x.std(); x.var(); stats.sem(x)
q1, q3 = x.quantile([.25,.75]); iqr = q3-q1
lim = (q1-1.5*iqr, q3+1.5*iqr); outliers = x[(x<lim[0])|(x>lim[1])]
stats.skew(x); stats.kurtosis(x, fisher=True)
cv = dados.groupby("g")[["a","b"]].apply(lambda d: d.std()/d.mean()*100)
z = stats.zscore(x); stats.norm.cdf(1.96)
```

**Pressupostos (pingouin)**
```python
for g, s in dados.groupby("grupo")["var"]:           # n>=30 por grupo no curso
    print(g, len(s)); print(pg.normality(s, method="shapiro").round(3))
pg.homoscedasticity(dv="var", group="grupo", data=dados)   # Levene; p<0,05 = variâncias diferentes
```

**Testes**
```python
# 2 grupos independentes (recomendado: Welch automático, devolve d e IC95% da diferença)
pg.ttest(a, b, paired=False, correction="auto")
stats.ttest_ind(a, b, equal_var=False)               # equivalente scipy (Welch)
stats.ttest_1samp(a, 15); stats.ttest_ind(a, b, equal_var=True)
pg.ttest(antes, depois, paired=True)                  # pareado
stats.mannwhitneyu(a, b, alternative="two-sided")
# 3+ grupos
stats.f_oneway(g1, g2, g3); stats.tukey_hsd(g1, g2, g3)       # clássico
pg.welch_anova(data=dados, dv="var", between="grupo")         # variâncias desiguais
pg.pairwise_gameshowell(data=dados, dv="var", between="grupo", effsize="cohen")  # colunas A,B,diff,pval,cohen
stats.kruskal(g1, g2, g3)
import scikit_posthocs as sp
sp.posthoc_dunn(dados, val_col="var", group_col="grupo")      # (aplicar correção de p, ex.: p_adjust="bonferroni" [complemento])
```
Saída do `pg.ttest`: colunas `T, dof, alternative, p-val, CI95%, cohen-d, BF10, power` no pingouin 0.5 (power já vem calculado).

**Gráfico para comparar grupos:** na exploração, boxplot e curva de densidade lado a lado (`sns.boxplot` e `sns.kdeplot` por grupo). No relatório vai barra simples ou linha (ver `../graficos.md`).

**p-valor no gráfico:** o curso escreve o p em cima das barras (pacote `statannotations`). No relatório VMB não fazemos isso: o p vai no "Como foi feito", com a frase-padrão, e o gráfico fica limpo. Se usar barra de erro, diga na nota se é desvio ou faixa de confiança.

## 3. Estrutura do relatório profissional (curso 04 e Modelo de relatório.pdf)

Formato: documento de ~3-4 páginas (PDF/Word), cabeçalho com [TÍTULO], responsável técnico e data de avaliação, escrito em **pirâmide invertida: conclusão e ação primeiro, método por último**. Fluxo do trabalho no notebook 04: (1) carregar/conhecer dados, (2) descritivas gerais e por segmento (`groupby` na variável-alvo), (3) gráficos exploratórios (boxplot+KDE), (4) pressupostos (Shapiro/Levene), (5) testes + post hoc + tamanho de efeito, (6) gráficos finais com p-valor, (7) relatório.

Seções, na ordem do modelo:
1. **Resumo executivo** (para o gestor que só lê isto). Três blocos fixos: contexto e escopo em 2-3 linhas (quantos registros, qual pergunta, taxa-base: "5.000 alunos, cancelamento 7,6% = 379"); **"O que encontramos"** (achado central em 1 frase); **"Por que isso importa"** (consequência de negócio, ex.: o perfil de risco é identificável antes do cancelamento, abre espaço para intervenção); **"Ações prioritárias"** (3 bullets, verbos de ação).
2. **Principais achados**: um bloco por tema, com título que já é a conclusão (não "Análise de suporte" e sim "Tempo de atendimento mostra ocorrências de demora excessiva"). Sob cada título, 2-3 bullets com números concretos e n de cada grupo (ex.: "ativos (n=4621) 77% vs cancelados (n=379) ~54%; diferença de 22-25 p.p."; "satisfação 7,3 vs 4,9; IC95% da diferença 2,27-2,52"). Linguagem calibrada: "possivelmente associados", "tendem a", "sugere" (não "causa").
3. **Implicações**: o que os achados significam para o negócio, cada uma com rótulo em negrito + interpretação e ressalva. Ex.: desempenho como termômetro de risco; suporte como ferramenta de retenção; plano mais caro = melhores resultados, **com a dupla explicação** (aluno mais engajado OU efeito do compromisso financeiro), ou seja, diz que a causalidade não está estabelecida.
4. **Ações sugeridas**, separadas em **curto prazo** (concretas, mensuráveis, com limiar: monitorar aprovação < 70%, alerta para atendimento > 8h e satisfação < 6, protocolo para espera > 24h, contato proativo) e **médio/longo prazo** (trilhas adaptativas, comunicação do valor dos planos, revisão de fluxos, indicador de risco, integração ao sistema de gestão). Limiares das ações vêm dos quartis e médias achadas (ex.: 75% atendidos em até 8h).
5. **Detalhamento técnico** (apêndice para quem audita): 5.1 análises descritivas (o que foi calculado: média ± DP, CV, assimetria, curtose); 5.2 análises inferenciais: quais testes de pressuposto (Shapiro, Levene, alfa 0,05), **por que** cada teste foi escolhido citando o resultado do pressuposto (ex.: "t de Welch dada a baixa assimetria e violação da homocedasticidade, W=26,13; p<0,001"), estatística no formato acadêmico (F(2,3155)=431,33; p<0,001), n por grupo, post hoc (Games-Howell), diferença e d com sua leitura ("efeito elevado").

Como apresentar resultados com gráficos:
- Barras com média por grupo, **rótulo do valor dentro da barra, barra de erro e linha de significância com p-valor** (statannotations), eixo com unidade ("em %"), categorias com nome legível ("Assinatura ativa", não 0/1), paleta única e tamanho enxuto (5x5 / 6x5). No relatório VMB, a paleta é a do painel padrão.
- Boxplot + KDE só na exploração; no relatório final, o gráfico que sustenta cada achado, um por achado.
- Um número-chave por frase; sempre diferença absoluta (p.p. ou pontos) além do percentual.

Dicas de redação/apresentação (implícitas no modelo):
- Título dos achados = a conclusão. Números sempre com n e unidade. Mesmo padrão de bullet em todo o documento.
- Separar fato (achado) de interpretação (implicação) de decisão (ação). Cada achado deve levar a pelo menos uma ação, e cada ação a um achado.
- Linguagem de associação, não de causa, a menos que haja experimento.
- Detalhe técnico no fim, em linguagem enxuta, para não afugentar o leitor executivo; no corpo, "estatisticamente significativo" + magnitude em termos de negócio.
- Citar o teste e o motivo da escolha, não só o p.

## 4. Armadilhas e erros que o material alerta

- Significância != relevância: n grande transforma qualquer diferença em p < 0,001. Sempre dê tamanho de efeito (d / eta²) e diferença em unidades de negócio. [cap. 22]
- p >= 0,05 não prova que não há diferença; só falta de evidência (e pode ser falta de poder/n). [cap. 20]
- Vários testes t entre 3+ grupos aumentam o erro tipo I: use ANOVA/Kruskal e depois post hoc, só se o global for significativo. [cap. 21]
- ANOVA/Kruskal significativos não dizem **quais** grupos diferem: precisa de Tukey/Games-Howell/Dunn.
- Não aplicar teste paramétrico sem checar normalidade e variâncias (Shapiro + Levene) e independência; amostra pequena/não normal vai para não paramétrico. Se Levene falhar, Welch.
- Aviso do próprio curso: o raciocínio dos 95%/região crítica z=±1,96 só vale para distribuição **simétrica e normal**; assimétricas têm outras propriedades.
- Média com outliers engana; assimetria positiva em preços/renda pede mediana. Amplitude depende só de dois pontos.
- Média não substitui dispersão: grupos com mesma média podem ter variação muito diferente (olhar DP, CV, IQR).
- Dados pareados tratados como independentes (ou o contrário) invalidam o teste; defina isso antes.
- Amostra por conveniência/viés compromete qualquer inferência; garantir representatividade (estratificar quando há grupos relevantes).
- Variável ordinal: a ordem tem de existir nos dados; não inventar hierarquia.
- Variável contínua que parece inteira (arredondada) continua contínua.
- Correlação/associação não é causa: o modelo de relatório usa "possivelmente associados" e oferece explicações alternativas.
- Reportar p-valor extremo como "p < 0,001" e não "p = 0"; informar n de cada grupo e qual teste/correção foi usado.
- Não olhar só o resultado geral: sempre segmentar (`groupby`) pela variável de interesse (ex.: cancelou ou não, plano, produto).
- Eta² e d: faixas de Cohen são referências gerais, não cortes absolutos; contexto manda.

## 5. Aplicação sugerida para dados da VMB (resumo operacional) [complemento]
- Rotina: descritivas gerais e por segmento (produto, assessor, faixa de renda, status) com `descritivas()` -> checar skew/outliers -> escolher média ou mediana -> comparar grupos pelo fluxo da seção 1.9 -> p + d + IC da diferença -> gráfico de barras com p -> relatório no formato da seção 3.
- Variáveis como prêmio/PA/patrimônio são assimétricas: preferir mediana e Mann-Whitney/Kruskal, ou Welch com n grande; reportar sempre n.
- Séries mensais (tendência), correlação e projeção não são cobertas por estes dois cursos: ver as outras notas.
