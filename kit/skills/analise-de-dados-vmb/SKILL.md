---
name: analise-de-dados-vmb
description: >-
  Analisa dados de trabalho de qualquer pessoa da VMB Invest: planilha, CSV ou
  Excel exportado de um sistema, de uma seguradora ou montado à mão. Limpa,
  explora, acha o que anda junto, tendência e sazonalidade, projeta os próximos
  meses com faixa provável, compara assessores, seguradoras, produtos ou ramos e
  entrega um relatório em português simples, na moldura VMB, com Excel quando
  pedirem. Use quando a pessoa disser "dá uma olhada nesses números", "o que
  esses dados mostram", "faz um ranking", "como vai fechar o ano", "quanto
  crescemos", "tem tendência?", quiser prever produção, prêmio, conversão ou
  vendas, ou pedir "revisa essa análise antes de eu mostrar". Não use para
  montar painel ou dashboard de acompanhamento (skill painel-padrao-vmb), para
  documento em PDF (skill documento-pdf-vmb) nem para só abrir, corrigir fórmula
  ou formatar planilha sem análise (skill xlsx, se existir).
---

# Análise de dados no padrão VMB

Método montado na Estratégia e Risco da VMB a partir dos cursos de análise de dados da Asimov: o jeito de trabalhar vem do curso "Análise de dados em 10 minutos com Claude Code"; a estatística, a exploração, a regressão e os modelos vêm dos outros cursos da formação "Analista de Dados". A projeção com sazonalidade, que a Asimov não ensina, foi acrescentada por nós. Depois vieram o modo rotina, a conferência em 6 itens, as regras de junção e de vazios, o pós-hoc, o relatório em 5 seções e a saída em Excel.

Quem analisa é o Claude. A pessoa que pediu recebe a resposta e não precisa saber estatística.

## Ambiente

- Python do kit: `~/.venvs/kit-vmb/bin/python` (criado pelo instalador do kit), com pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib, seaborn, openpyxl e pingouin. Se a variável `PY` estiver definida, use o Python dela.
- Conferir o ambiente: `bash ~/.claude/skills/analise-de-dados-vmb/scripts/checar_ambiente.sh`. Se faltar algo, ele diz o comando para criar. **Não instale nada sem o OK da pessoa.**
- Kit de funções: `scripts/analista.py`. Comece todo script assim:

```python
import os, sys
sys.path.insert(0, os.path.expanduser("~/.claude/skills/analise-de-dados-vmb/scripts"))
from analista import *
```

As funções mais usadas são estas (a lista completa está no topo do arquivo):
- `ler(caminho)`: lê CSV ou Excel brasileiro e já confere a leitura.
- `perfil(df)`: resume cada coluna da tabela.
- `numero_br()` e `para_data()`: convertem texto em número e em data.
- `serie_mensal()`, `ano_contra_ano()`, `acumulado_12m()` e `decompor()`: séries no tempo.
- `projetar()` e `fechamento_do_ano()`: projeção com teste e faixa.
- `correlacoes()` e `correlacao_de_variacoes()`: o que anda junto.
- `taxa()` e `taxas_por_grupo()`: conversão com faixa de confiança.
- `comparar_grupos()`: o teste certo e o tamanho do efeito (também num sentido só e para a população inteira); `pos_hoc()`: qual par difere.
- `concentracao()` e `contribuicao()`: o que explica o resultado.
- `funil_filtros()`, `conferir_juncao()`, `nulos()` e `rotular_nulos()`: filtrar, juntar e tratar vazio sem perder nem inflar linhas.
- `descritiva()`, `ficha_por_grupo()`, `lider_por_periodo()` e `fora_do_padrao()`: a ficha de cada grupo, quem liderou cada mês, o que destoa.
- `confere_total()` e `conferencia()`: o total contra a fonte e a conferência em 6 itens antes de entregar.
- `grafico_*()`, `dois_temas()` e `cor()`: gráficos no padrão VMB, nos modos claro e escuro (série com eventos, barras sem base pequena, mapa de calor mês x ano).
- `cartao_destaque()`, `cartao()`, `achado()` e `montar_relatorio()`: o relatório na moldura VMB; `salvar_excel()`: as tabelas num Excel formatado.
- `reais()`, `reais_curto()`, `pct()` e `num()`: números no formato brasileiro.

Rode sempre com o Python do kit: `~/.venvs/kit-vmb/bin/python analise.py`.

### Teste rápido (uma vez por máquina, ou quando algo parecer errado)

```bash
~/.venvs/kit-vmb/bin/python ~/.claude/skills/analise-de-dados-vmb/scripts/autoteste.py /tmp/teste-analise
bash ~/.claude/skills/analise-de-dados-vmb/scripts/print_relatorio.sh /tmp/teste-analise/relatorio.html 1280 3600
```

O autoteste inventa uma base de vendas de seguro, roda todas as funções, confere os casos com resultado conhecido e monta um relatório de exemplo em `/tmp/teste-analise/relatorio.html`. Termina com "Autoteste concluído". A pasta de saída fica sempre fora da skill. Abra o PNG do print com Read e confira o logo, os números e os gráficos.

## Regras da VMB (valem sempre)

1. **Dado de cliente não sai do Mac.** Nome, CPF, telefone, e-mail e endereço ficam só na cópia local. Relatório, gráfico, página publicada e qualquer coisa que vá para o Drive compartilhado levam só números agregados ou rótulos sem identificação ("Cliente 1"). Para analisar, não é preciso identificar ninguém: retire essas colunas logo depois de ler.
2. **Remuneração não aparece.** Nada de comissão, repasse ou ganho de alguém em relatório, gráfico ou Excel que vai circular, ainda mais em material de treinamento ou para os assessores.
3. **Sistemas da VMB: só leitura.** A pessoa exporta o arquivo ou faz o login ela mesma. O Claude nunca digita senha e nunca altera nada no sistema. Depois de ler, confira os totais com o que a tela do sistema mostra. O sistema da Corretora se chama "Sistema VMB".
4. **Português simples, sem jargão.** Quem lê entende o negócio, não estatística. Diga "anda junto" em vez de "correlação positiva" e "faixa provável" em vez de "intervalo de confiança". O termo técnico fica no "Como foi feito".
5. **Números no padrão brasileiro:** `R$ 1.234,56`, `R$ 3,2 mi`, `12,5%`, `jan/26`.
6. **Diga sempre qual métrica está usando:** P.A. (prêmio anualizado), prêmio mensal, 1ª parcela, número de apólices ou receita. Um sistema pode chamar de "produção" uma coisa que não é faturamento (por exemplo, só a 1ª parcela). Pergunte qual é antes de somar.

## O fluxo

**Dois modos** (detalhe em `references/rotina-e-conferencia.md`, seção 1):
- **Descoberta:** base nova ou pergunta aberta. Monte o dicionário das colunas, ofereça o menu de perguntas por tema em múltipla escolha e siga o ciclo de uma pergunta por vez.
- **Rotina:** a mesma análise todo mês ("refaz outubro", "os números do mês"). Na primeira vez, salve na pasta o prompt de 4 partes (`templates/rotina-prompt.md`) e o script `templates/rotina.py`, com o CONFIG no topo. Nos meses seguintes, troque só o período e rode: sai o relatório, o Excel e a conferência. Achado surpreendente numa rotina vira pergunta do modo descoberta antes de ir ao relatório.

### 1. Entender a pergunta antes de abrir o código

Faça 2 a 4 perguntas curtas, com AskUserQuestion e opções de múltipla escolha (funciona bem com quem não é técnico). Pergunte só o que não está na memória, no CLAUDE.md ou numa análise anterior.
- Que decisão sai disto? (Exemplos: meta do ano que vem, onde pôr esforço, o que mostrar na reunião.)
- Quem vai ler? (A própria pessoa, os sócios, os assessores, um cliente.) Isso define o tom e o que pode aparecer.
- O que significa cada coluna ambígua? Qual data vale (venda, emissão ou implantação)? Qual valor (P.A., prêmio mensal ou 1ª parcela)?
- Qual período e o que fica de fora (cancelados, recusados, testes)?

Não invente o objetivo. Sem pergunta de negócio, a análise vira estatística à toa.

### 2. Montar a pasta da análise

Padrão: `~/Documents/Análises VMB/AAAA-MM-DD_tema/`, uma pasta no Mac da pessoa, fora do Drive compartilhado e fora de qualquer página do Claude, porque o dado bruto pode ter cliente.

```
dados/        cópia do arquivo original (nunca alterar o original)
analise.py    o código, em blocos "# %% Pergunta: ...", que roda de cima a baixo
saidas/       gráficos (PNG) e tabelas
relatorio.html  a entrega (só agregados)
```

Copie `templates/CLAUDE-projeto.md` para a pasta como `CLAUDE.md` quando a análise for longa ou for continuar em outra conversa. Se a pessoa preferir outro lugar no Mac, use o dela, desde que não seja pasta compartilhada.

### 3. Ler e conferir a leitura (uma vez)

Use `ler(caminho)`. Ele detecta encoding, separador e decimal e mostra o tamanho da tabela, os tipos, as primeiras linhas e os alertas. Corrija até ficar limpo:
- Acento quebrado: o encoding está errado. Tente `encoding="latin-1"` ou `"utf-8"`.
- Tudo numa coluna só: o separador está errado.
- Número que virou texto: use `numero_br()`. Data que virou texto: use `para_data()`, que lê o dia primeiro.
- Título ou linhas antes do cabeçalho: use `skiprows`. Colunas "Unnamed" indicam cabeçalho torto.
- Excel com várias abas: veja as abas listadas e escolha a certa.

Confira o total com a fonte: some a coluna de valor e compare com o número que a pessoa conhece ou com o total do sistema. **Dado lido errado contamina tudo o que vem depois.**

### 4. Conhecer e limpar

- Rode `perfil(df)`: veja tipos, nulos, número de valores únicos e exemplos.
- **Vazios:** rode `nulos(df)` e siga a regra.
  - Até 5%: tire só na conta que usa a coluna.
  - Até um terço: mostre à parte.
  - Acima disso: "Não identificado".
  - Nunca preencha fluxo (venda, prêmio) com média ou com o mês anterior.
- **Filtros:** aplique com `funil_filtros()`, que mostra quanto sobra a cada passo e o menor grupo.
  - O fim do período é `< primeiro dia do mês seguinte`.
  - Todo número sai da base filtrada.
- **Junções (o PROCV):** sempre com `conferir_juncao()`. Chave repetida infla a soma; linha sem par é grafia diferente e pede de-para.
- **pandas 2.x:** `groupby().sum()` junta texto e `pivot_table` faz média por padrão. Diga sempre a coluna e o `aggfunc` (lista completa na referência, seção 6).
- Procure linhas duplicadas, que podem ser erro ou parcelas.
- Procure valores impossíveis (prêmio negativo, data no futuro) e categorias escritas de jeitos diferentes ("Seguradora Alfa", "SEGURADORA ALFA S.A.").
- Veja os extremos: um contrato PJ grande pode puxar a média sozinho. Prefira a mediana para dinheiro e mostre os extremos à parte.
- **Mês incompleto:** `serie_mensal()` avisa. Tire o mês da tendência ou compare só os mesmos dias.
- Cada transformação termina mostrando uma amostra das colunas afetadas, para conferir.

### 5. O ciclo: uma pergunta de cada vez

Para cada coisa que quiser descobrir:
1. **Pergunta.** Escreva a pergunta de negócio em uma frase ("Quais seguradoras puxaram o crescimento do ano?"), não o nome da técnica ("análise bivariada").
2. **Código curto** que responde só aquela pergunta.
3. **Rode e leia** o resultado de verdade.
4. **Revisão crítica** antes de concluir (ver a lista abaixo). Se não passar, ajuste o cálculo: mostre o n, troque o número absoluto por taxa, compare o mesmo período.
5. **Interprete** em 1 a 3 frases: o que isso significa para a decisão. Não repita a tabela.
6. **Próxima pergunta,** escolhida a partir do que acabou de aprender.

Não escreva a análise inteira de uma vez para rodar depois. Guarde cada bloco no `analise.py` e, no fim, rode o arquivo inteiro de cima a baixo para garantir que funciona.

### 6. Que ferramenta para que pergunta

| A pessoa quer saber | Use | Detalhe em |
|---|---|---|
| Como evoluiu, se está crescendo | `serie_mensal`, `grafico_serie` (média de 3 meses), `acumulado_12m`, `ano_contra_ano` | references/projecoes-e-tendencias.md |
| Se tem mês forte e fraco (sazonalidade) | `decompor` (24+ meses), tabela mês x ano | idem |
| Quanto vai dar nos próximos meses, como fecha o ano | `projetar`, `fechamento_do_ano`, `grafico_projecao` | idem |
| O que anda junto com o quê | `correlacoes` (Spearman), `grafico_dispersao`, `grafico_heatmap_correlacao`; para séries no tempo, `correlacao_de_variacoes` | references/curso/exploracao-e-correlacao.md |
| Sazonalidade e crescimento de relance | `grafico_heatmap_mes_ano` | references/rotina-e-conferencia.md |
| Se um grupo é diferente do outro de verdade | `comparar_grupos` (teste e tamanho do efeito); com 3+ grupos e diferença, `pos_hoc` | references/rotina-e-conferencia.md, seção 7 |
| Conversão, taxa de fechamento, cancelamento | `taxa`, `taxas_por_grupo` (com n e faixa); ranking com `grafico_barras(n=, min_n=30)` | references/curso/estatistica-e-relatorio.md |
| Quem concentra o resultado | `concentracao`, `ficha_por_grupo`, `grafico_barras` ordenado | references/graficos.md |
| Quem liderou cada mês | `lider_por_periodo` (por valor, com participação e vantagem) | references/rotina-e-conferencia.md |
| Que mês ou caso destoa | `fora_do_padrao` (Z ou Tukey, com percentil), depois investigar a linha | idem |
| O que explica a subida ou a queda | `contribuicao` entre dois períodos, depois aprofundar no grupo que mais mexeu | references/projecoes-e-tendencias.md |
| Perfis de clientes ou assessores | KMeans com variáveis escaladas | references/curso/regressao-e-machine-learning.md |
| O que mais pesa no resultado, chance de fechar | Floresta com importância por permutação; regressão logística | idem |

**Funil de etapas** (por exemplo: R1 e R2, a primeira e a segunda reunião com o cliente; depois proposta e apólice): para a conversão, conte quem chegou a cada etapa, não onde cada negócio está hoje. Quem entrou há pouco ainda não teve tempo de converter: compare por safra (mês de entrada).

### 7. Revisão crítica (todo achado passa por ela)

- **População ou amostra?**
  - Se a pergunta é só **descrever o que aconteceu** com todos os casos ("quanto cada seguradora vendeu no ano"), a diferença já é real. A descritiva basta, sem teste nem p-valor (`comparar_grupos(..., populacao=True)`).
  - Se a pergunta é sobre o **processo ou o futuro** ("quem converte melhor", "vai continuar assim"), os dados são amostra do processo. Aí o teste, a faixa e o n valem, ainda mais com base pequena.
- **O n está visível?** Toda taxa ou média vem com o tamanho da base. Taxa sobre base pequena (menos de ~30) é ruído; num ranking por taxa, um caso só pode liderar.
- **É participação ou taxa?** "Assessor A tem 30% das vendas" mede tamanho. "Assessor A converte 1,5 vez mais" mede desempenho. Responda à pergunta certa.
- **Tem outra explicação?** Mais exposição, mais clientes, mês com mais dias úteis, uma regra que mudou, um contrato grande, uma campanha.
- **A janela é pequena ou a comparação é injusta?** Compare o mesmo período (jan–set contra jan–set) e o mesmo mês do ano anterior. Um mês só não é tendência.
- **Estou afirmando causa?** Os dados mostram associação. Escreva "anda junto", "tende a", "sugere". Causa só com experimento ou com uma explicação muito sólida, e mesmo assim deixe a ressalva.
- **Diferença estatística não é diferença que importa.** Sempre mostre o tamanho, em R$, em pontos percentuais ou pelo tamanho do efeito.
- **O número bate com a fonte?** Confira de novo 2 ou 3 totais do relatório com a planilha.

Se o achado não se sustenta, diga isso. "Não dá para afirmar" é uma conclusão válida.

### 8. Gráficos

Siga `references/graficos.md`. As cores são as do painel padrão da VMB (as mesmas da skill `painel-padrao-vmb`), e cada gráfico do relatório sai nos dois modos com `dois_temas()`. Em resumo:
- Barra para comparar, ordenada por valor e horizontal quando os nomes são longos.
- Linha para tempo.
- Dispersão para relação entre dois números.
- Nunca gráfico de pizza no relatório: parte de um todo vai em barra. (No painel, a régua aceita rosca até 5 partes.)
- Um destaque por gráfico, título que diz o achado, rótulo direto na barra, barra começando no zero.

As funções `grafico_*` já seguem isso.

### 9. Conferir (6 itens) antes de entregar

Rode `conferencia(funil=..., metricas=..., bate=..., faltantes=..., plausivel=..., reroda=...)`:
1. as linhas depois de cada filtro;
2. a regra de cada métrica escrita;
3. o que deveria bater bate (`confere_total` com a fonte);
4. os vazios tratados e ditos;
5. os números plausíveis;
6. o script rodando de novo de cima a baixo.

O que não passar é corrigido ou vai para "Cuidados ao ler". Detalhe em `references/rotina-e-conferencia.md`, seção 2.

### 10. Entregar

Siga `references/relatorio.md`. São 5 seções; o resumo se escreve **por último**, depois dos achados:
1. **Resumo:** o que encontramos e por que importa.
2. **Achados:** o título de cada um é a conclusão, com números, n e um gráfico. A projeção, quando houver, vem logo depois, na seção própria (`projecao=achado(...)`), com faixa e premissas.
3. **Implicações** (`implicacoes=[...]`): o que isso significa, com as explicações alternativas.
4. **O que fazer** (`acoes={"curto": [...], "medio": [...]}`): agora e nos próximos meses, com limiar tirado do próprio dado (por exemplo, o 3º quartil).
5. **Detalhamento:** cuidados ao ler e como foi feito, com a frase-padrão dos testes, para outro analista replicar.

Se quem lê vai mexer nos números, mande também o Excel (`salvar_excel`), com arquivo novo e só agregados quando sair do Mac.

O relatório é um HTML de arquivo único, **na moldura VMB** (o mesmo visual do painel padrão: logo, cores, letras e botão Claro / Escuro). Monte com `montar_relatorio(destino, titulo=..., subtitulo=fonte, area=..., encontramos=..., importa=..., acoes={"curto": [...], "medio": [...]}, destaque=cartao_destaque(...), cartoes=[cartao(...)], achados=[achado(...)], projecao=achado(...), implicacoes=[...], cuidados=[...], metodo=..., periodo=..., data_dados=...)` (`acoes` ainda aceita uma lista simples). Em `area`, ponha a área de quem pediu (por exemplo, "Estratégia e Risco" ou "Assessoria"); sem ela, sai "VMB Invest". A função preenche `templates/relatorio.html` e embute o logo e os gráficos. O exemplo completo está no fim de `scripts/autoteste.py`.

**Confira na tela antes de entregar:**
- `bash ~/.claude/skills/analise-de-dados-vmb/scripts/print_relatorio.sh relatorio.html` (computador, claro);
- `... relatorio.html 1440 3600 escuro`;
- `... relatorio.html 500 6400` (estreito).

Abra os PNG com Read, em pedaços.

No chat, responda com as 3 a 5 conclusões principais e o caminho do relatório. Publicar como página do Claude (Artifact) só com números agregados; ofereça antes.

## Erros que mais acontecem (e o que fazer)

- Mês incompleto parece queda: tire-o ou compare os mesmos dias.
- Duas séries que crescem no tempo sempre "andam juntas": use `correlacao_de_variacoes`.
- Média puxada por um contrato grande: use a mediana e mostre os extremos à parte.
- Ranking por taxa com base pequena: mostre o n e marque as bases pequenas.
- Projeção como número único: dê sempre a faixa e o modelo testado no passado.
- Projetar longe demais: o horizonte vai até metade do histórico. Com menos de 24 meses não há sazonalidade; com menos de 12, é só indicativo.
- Comparar a soma do ano corrente até outubro com o ano inteiro anterior: compare o acumulado dos mesmos meses.
- Misturar 1ª parcela com P.A. ou receita: diga sempre a métrica.
- Junção que infla a soma (chave repetida) ou que perde linhas (`inner` sem querer): use `conferir_juncao`.
- Gráfico ou total feito com a base sem o filtro de datas: todo número sai da base filtrada.
- Último dia do período perdido porque a data tem hora: filtre com `< dia seguinte`.
- "Principal" medido por quantidade quando a pergunta era valor: diga qual é e meça por valor.
- Teste estatístico para só descrever um período que já está inteiro na base: descritiva basta. Para "quem converte melhor", que é pergunta sobre o processo, o teste e o n continuam valendo.
- Marcar "mês fora do padrão" com Z de 1,96: cerca de 5% dos meses normais saem marcados por acaso. O `fora_do_padrao` usa 2,5 e Tukey sobre o log para dinheiro.
- Muitas comparações par a par sem correção: use `pos_hoc` (Holm), senão algum par "dá diferença" por acaso.

## Referências desta skill

- `references/rotina-e-conferencia.md`: os dois modos, a conferência em 6 itens, junção, vazios, período e filtro, pandas 2.x, a ordem dos testes com a frase-padrão, gráficos e Excel.
- `templates/rotina.py` e `templates/rotina-prompt.md`: o script e o prompt de 4 partes do modo rotina.
- `templates/CLAUDE-projeto.md`: as regras da pasta de uma análise longa.
- `references/projecoes-e-tendencias.md`: séries no tempo, sazonalidade, projeção, fechamento do ano e explicação de variações. Não vem da Asimov.
- `references/graficos.md`: tipo certo de gráfico e estilo.
- `references/relatorio.md`: estrutura do relatório e como montar o HTML.
- `references/curso/`: as nossas notas dos cursos da Asimov, separando o que é do curso do que acrescentamos.
  - `estatistica-e-relatorio.md`: testes e tamanho de efeito.
  - `exploracao-e-correlacao.md`: análise exploratória e correlação.
  - `regressao-e-machine-learning.md`: regressão, segmentação e floresta.
  - `projetos-e-probabilidade.md`: os projetos práticos e a probabilidade.

## Opcional: caderno Jupyter

O Jupyter não vem no kit. Se a pessoa quiser ver o código e os gráficos num caderno, peça o OK dela antes de instalar (`~/.venvs/kit-vmb/bin/python -m pip install jupyterlab`) e rode `~/.venvs/kit-vmb/bin/jupyter lab` na pasta da análise. O caminho padrão desta skill é o script mais o relatório.
