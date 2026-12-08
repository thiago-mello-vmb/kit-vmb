# Rotina, conferência e as regras de dado

**De onde vem:** os cursos da Asimov, com as nossas regras.
- Fundamentos de análise de dados com IA;
- Análise de dados em 10 minutos com Claude Code;
- Python para dados;
- Pandas e SQL;
- Python para usuários de Excel;
- Relatório profissional;
- Estatística para iniciantes.

## 1. Dois modos de trabalho

### Descoberta: a base é nova ou a pergunta é aberta
1. **Leia e monte o dicionário das colunas.**
   - Depois de `ler()` e `perfil()`, escreva uma tabela curta com coluna, o que é, tipo, exemplo e dúvida.
   - Tire as dúvidas com quem pediu em múltipla escolha, numa rodada só: qual data vale, qual valor, o que fica de fora.
2. **Ofereça o menu de perguntas por tema,** em múltipla escolha. A pessoa escolhe por onde começar.
   - **Evolução:** está crescendo? contra o mesmo mês do ano anterior?
   - **Quem puxa:** quem concentra? quem liderou cada mês?
   - **Conversão:** R1 para R2, por assessor ou por seguradora, sempre com o n.
   - **Diferença entre grupos:** é real ou é acaso? qual par difere?
   - **Fora do padrão:** que mês ou que caso destoa, e por quê?
   - **Projeção:** como fecha o ano?
3. **Uma pergunta por vez** (o ciclo do SKILL.md).

### Rotina: a mesma análise, todo mês
- **Na primeira vez, salve na pasta da análise:**
  - `rotina.md`: o prompt de 4 partes (molde em `templates/rotina-prompt.md`):
    - **papel:** analista de dados da área de quem pediu;
    - **contexto:** a fonte, o período e o que é cada linha;
    - **tarefa:** o que calcular, com a regra de cada métrica;
    - **restrições:** formato, filtros, gráficos, o que nunca mostrar.
  - `rotina.py`: o script do molde `templates/rotina.py`, com o CONFIG no topo.
- **No mês seguinte,** muda só o período no CONFIG. O script refaz tudo de cima a baixo em segundos e entrega:
  - o relatório HTML;
  - o Excel (`salvar_excel`);
  - a conferência em 6 itens impressa no fim.
- **Achado novo ou surpreendente numa rotina:** não vai direto ao relatório. Vira uma pergunta do modo descoberta; investigue até a linha antes de concluir.

## 2. A conferência em 6 itens (antes de entregar)

Rode `conferencia(funil=..., metricas=..., bate=..., faltantes=..., plausivel=..., reroda=...)`. O que não passar é corrigido ou entra em "Cuidados ao ler".

1. **Funil:** as linhas depois de cada filtro (`funil_filtros`). Nenhum sumiço sem explicação; um passo que corta quase tudo é suspeito.
2. **Métricas:** a regra de cada uma está escrita. Qual valor (P.A., prêmio, 1ª parcela), qual data (venda, emissão, implantação), o que fica de fora (cancelado, recusado, teste).
3. **Bate:**
   - o total confere com a fonte (`confere_total`), seja a tela do sistema ou a planilha oficial;
   - a soma das partes é igual ao todo;
   - campos que deveriam ser iguais (data de venda e de emissão, assessor nas duas bases) estão iguais.
4. **Faltantes:** os vazios foram tratados pela regra da seção 4 (`nulos`) e ditos no relatório.
5. **Plausível:**
   - a ordem de grandeza está certa e o sinal também;
   - nenhum mês incompleto entrou como queda;
   - os extremos foram vistos (`fora_do_padrao`);
   - correlação de 0,98 em dado real é suspeita.
6. **Reroda:** o script roda de cima a baixo de novo e dá o mesmo resultado.

## 3. Junção (o PROCV)

- **Use `conferir_juncao(a, b, chave)`** no lugar de `pd.merge` sempre que a soma depois importar.
- **Chave repetida na tabela da direita duplica linhas e infla a soma.** Antes de juntar, agregue a direita ou tire as repetidas.
- **`how="left"` é o padrão:** nenhuma linha da sua base some. `inner` corta quem não achou par, e isso precisa ser uma decisão, não um acidente.
- **Linha sem par quase sempre é grafia diferente** ("SEGURADORA ALFA" x "Seguradora Alfa S.A."). Faça um de-para e junte de novo.
- **Base sem coluna única:** monte uma chave composta (assessor + mês). Cuidado com `to_dict()` + `map()`: ele guarda só o último valor repetido, sem avisar.
- **Chave vazia não casa com nada.** O pandas casaria vazio com vazio; a função conta como sem par.
- **Chave com tipos diferentes** (número x texto) não casa: converta antes. A função avisa.
- **Os exemplos de chave saem mascarados** ("As… (10 caracteres)"), porque podem ser nome ou CPF de cliente e entram no contexto da conversa. Use `mascarar=False` só se a chave não identificar ninguém. Nunca vão ao relatório.

## 4. Vazios (nulos)

- **Soma e média ignoram o vazio sem avisar.** Confira com `value_counts(dropna=False)` e compare `value_counts().sum()` com o total de linhas.
- **A regra (`nulos(df)` aplica):**
  - até 5% vazio: tire as linhas só na conta que usa aquela coluna;
  - **coluna de texto** (seguradora, assessor):
    - de 5% até um terço: mantenha e mostre à parte ("sem informação");
    - acima de um terço: rotule "Não identificado" (`rotular_nulos`) e diga no relatório;
  - **coluna de número** (prêmio, idade): nunca vira rótulo. Calcule só com os preenchidos e diga o n; acima de um terço, não use como base principal.
- **Grupo sem nome não some:** `ficha_por_grupo` e `lider_por_periodo` põem o vazio como "Não identificado" e avisam. Se não, um grupo grande sem nome distorceria a participação.
- **Nunca preencha fluxo** (venda, prêmio, P.A.) com média ou com o mês anterior.
  - Preencher para a frente (`ffill`) só vale para nível que continua valendo: saldo, preço vigente, status.
  - Ano que falta na série pode ser interpolado só se ficar marcado como estimado, com outra cor no gráfico.

## 5. Período e filtro (armadilhas que aparecem até nas aulas)

- **Todo número vem da base filtrada.** Um gráfico feito com a base sem o filtro de datas é erro comum, visto até em aula.
- **Fim do período:** use `data < primeiro dia do mês seguinte`, e não `<= último dia`. Data com hora (`datetime`) no último dia fica de fora do `<=`; para tirar a hora, use `.dt.normalize()`.
- **Mês a mais ou a menos:** use `pd.DateOffset(months=1)`, não 30 dias.
- **"Principal" é por valor (soma), não por quantidade,** salvo quando pedirem quantidade. `lider_por_periodo` e `ficha_por_grupo` medem por valor.
- **Valor fora do padrão de escrita** ("Porto Alegre/RS" num campo que só tem cidade) quebra o agrupamento. Padronize antes.

## 6. pandas 2.x (o que mudou desde as aulas)

- **`groupby().sum()` concatena colunas de texto** e `.mean()` em texto dá erro. Selecione as colunas numéricas ou use `numeric_only=True`.
- **`pivot_table` faz média por padrão.** Diga sempre `aggfunc="sum"` (ou o que for) e `margins=True` para ter o total geral.
- **Outras trocas:**

  | Obsoleto (dá aviso ou erro) | Use |
  |---|---|
  | `fillna(method="ffill")` | `.ffill()` |
  | `df.append` | `pd.concat` |
  | `df.corr()` com texto | `df.corr(numeric_only=True)` |

- **CSV brasileiro:** `sep=";"`, `decimal=","` e às vezes `encoding="Windows-1252"`, como no Portal da Transparência. O `ler()` detecta sozinho; confira o acento.

## 7. Estatística: a ordem certa

1. **População ou amostra?** Depende da pergunta, não só da base.
   - **Descrever o que aconteceu** com todos os casos ("quanto cada seguradora vendeu em 2026"): a diferença observada já é a real. Mostre a descritiva e não faça teste: `comparar_grupos(..., populacao=True)`.
   - **Processo ou futuro** ("quem converte melhor", "vai continuar assim"): mesmo com todos os casos, eles são uma amostra do processo. O teste, a faixa e o n valem, ainda mais com base pequena; taxa sobre menos de 30 casos é ruído.
2. **Pressupostos:** Shapiro (normalidade) e Levene (variâncias). Aqui se quer p > 0,05. Com n >= 30 por grupo, Welch aguenta normalidade imperfeita; a homogeneidade pesa mais na ANOVA.
3. **O teste (`comparar_grupos`):**
   - 2 grupos: t de Welch ou Mann-Whitney;
   - 3 ou mais: ANOVA de Welch ou Kruskal.
   - **Num sentido só** (`lado="maior"`, `ordem=(A, B)`) apenas se a direção foi decidida antes de ver os dados.
4. **Pós-hoc, só se o teste deu p < 0,05 (`pos_hoc`):** Games-Howell, ou Mann-Whitney par a par com Holm, que controla o erro de muitas comparações. A analogia do dado: rode muitas vezes e uma hora sai 6.
5. **Tamanho do efeito sempre ao lado do p,** com a diferença na unidade do negócio (R$, pontos). Significância não é importância: "são outros 500".
6. **Linguagem:**
   - "não rejeitar" não prova que são iguais;
   - Mann-Whitney compara posições, não médias;
   - **Escore Z (`fora_do_padrao`):** só vale para série simétrica, e o padrão é 2,5. Com 1,96, cerca de 5% dos meses normais saem marcados por acaso. Em dinheiro, que é torto, o `auto` usa Tukey sobre o log.

**Frase-padrão do "Como foi feito"** (para outro analista replicar):
> A comparação entre A (n = 1.547), B (n = 2.023) e C (n = 1.430) indica diferença (ANOVA de Welch, F(2; 3.155) = 431,3; p < 0,001). O pós-hoc de Games-Howell mostra que só C difere dos outros, em R$ 180 por mês na média (efeito médio, d = 0,52). As variâncias diferem (Levene, W = 12,4; p < 0,001), por isso Welch.

## 8. Gráficos: o que entrou

- **Grupo com menos de 30 casos sai do ranking,** com nota no rodapé: `grafico_barras(..., n=n_por_item, min_n=30)`.
- **Eventos anotados na série:** `grafico_serie(..., eventos={"2026-05-01": "regra nova"})`. Quem lê liga a curva ao que aconteceu.
- **Sazonalidade e crescimento de uma vez:** `grafico_heatmap_mes_ano(serie)`.
  - No texto, não escreva "mais escuro = maior": no modo escuro a escala do Kit inverte e o maior fica mais claro. Diga "a cor mais forte" ou cite o número da célula.
  - Antes de escrever "dezembro é sempre o pico", conte em quantos anos completos ele foi o maior mês.
- **Nunca notação científica.** Eixo em mil ou em mi de R$ (o kit já faz).
- **Agrupe em faixas antes de tirar a média** (idade, prêmio).
- **Exploração é diferente de entrega:** boxplot e densidade ficam na exploração; ao relatório vai barra simples ou linha.

## 9. Excel

- **`salvar_excel({"Resumo": t1, "Por assessor": t2}, caminho, formatos={"P.A.": "reais", "conversão": "pct"})`.** Sai com cabeçalho destacado, largura certa, a 1ª linha congelada e filtro.
- **Arquivo novo, com a data no nome.** A função recusa gravar por cima e recusa sobrescrever planilha que tem fórmula.
- **Excel com cliente fica na pasta local** da análise. O que vai para fora leva só agregados.
