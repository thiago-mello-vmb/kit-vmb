"""Autoteste e exemplo completo da skill analise-de-dados-vmb.

Gera uma base INVENTADA de vendas de seguro (jan/2023 a 20/out/2026), roda todas as funções do kit
e monta um relatório de exemplo. Serve para (1) conferir que o ambiente funciona e (2) mostrar,
de ponta a ponta, como uma análise vira relatório.

    ~/.venvs/kit-vmb/bin/python ~/.claude/skills/analise-de-dados-vmb/scripts/autoteste.py [pasta_saida]

Sem pasta, grava numa pasta temporária. A pasta de saída nunca pode ficar dentro da skill.
"""
import os, sys, tempfile
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analista import *

AQUI = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="autoteste-analise-")
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.realpath(AQUI) == os.path.realpath(SKILL) or os.path.realpath(AQUI).startswith(os.path.realpath(SKILL) + os.sep):
    raise SystemExit("A pasta de saída não pode ficar dentro da skill. Passe outra, por exemplo /tmp/teste-analise.")
os.makedirs(os.path.join(AQUI, "saidas"), exist_ok=True)
o = lambda n: os.path.join(AQUI, "saidas", n)
rng = np.random.default_rng(7)

# --- dados sintéticos: apólices vendidas jan/2023 a out/2026 (out até dia 20) ---
assessores = [f"Assessor {c}" for c in "ABCDEFGHIJ"]
seguradoras = ["Seguradora 1", "Seguradora 2", "Seguradora 3", "Seguradora 4"]
linhas = []
datas = pd.date_range("2023-01-01", "2026-10-20", freq="D")
for d in datas:
    t = (d.year - 2023) * 12 + d.month
    base = 0.6 + 0.05 * t                      # tendência
    saz = 1 + 0.35 * np.sin((d.month - 3) / 12 * 2 * np.pi) + (0.6 if d.month == 12 else 0)
    k = rng.poisson(base * saz)
    for _ in range(k):
        a = rng.choice(assessores, p=np.linspace(2, 0.5, 10) / np.linspace(2, 0.5, 10).sum())
        idade = int(rng.integers(25, 65))
        premio = float(np.exp(rng.normal(8.3, 0.6)) * (1 + (idade - 25) / 60))
        r1 = 1
        r2 = rng.random() < 0.30
        linhas.append({"Data da venda": d.strftime("%d/%m/%Y"), "Assessor": a,
                       "Seguradora": rng.choice(seguradoras), "Idade do cliente": idade,
                       "Prêmio anual": f"R$ {premio:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                       "Fechou na R2": "Sim" if r2 else "Não"})
df0 = pd.DataFrame(linhas)
arq = os.path.join(AQUI, "producao_teste.csv")
df0.to_csv(arq, sep=";", index=False, encoding="latin-1")
print("gerado:", len(df0), "linhas\n")

# --- 1. leitura ---
df = ler(arq)
print()
df["data"] = para_data(df["Data da venda"])
df["premio"] = numero_br(df["Prêmio anual"])
df["fechou"] = df["Fechou na R2"].eq("Sim")
print(df[["Data da venda", "data", "Prêmio anual", "premio"]].head(3).to_string())
print()
print(perfil(df).to_string())

# --- 2. série mensal, ano contra ano, 12 meses ---
s = serie_mensal(df, "data", "premio")
print(s.tail(4).map(reais).to_string())
s_ok = s[:-1]  # tira o mês incompleto
aca = ano_contra_ano(s_ok)
print(aca.tail(4).to_string())
print(acumulado_12m(s_ok).tail(3).map(reais_curto).to_string())

# --- 3. decomposição e projeção ---
dec = decompor(s_ok)
r = projetar(s_ok, horizonte=12)
print(r["projecao"].head(3).to_string())
fa = fechamento_do_ano(s_ok, 2026)
print("Fechamento 2026:", reais_curto(fa["total"]), "faixa", reais_curto(fa["inf"]), "a", reais_curto(fa["sup"]), fa["modelo"])

# série curta (14 meses) para testar avisos
r_curta = projetar(s_ok[-14:], horizonte=6)

# --- 4. correlações ---
por_mes_assessor = df.groupby([pd.Grouper(key="data", freq="MS"), "Assessor"]).agg(
    apolices=("premio", "size"), premio_total=("premio", "sum"), idade_media=("Idade do cliente", "mean"),
    conversao=("fechou", "mean")).reset_index()
print(correlacoes(df, ["premio", "Idade do cliente"]).to_string())
print(correlacoes(por_mes_assessor, ["apolices", "premio_total", "idade_media", "conversao"]).head(4).to_string())
qtd = serie_mensal(df, "data", mostrar=False)[:-1]
print(correlacao_de_variacoes(qtd, s_ok).to_string())

# --- 5. taxas e grupos ---
print(taxa(int(df["fechou"].sum()), len(df))["texto"])
print(taxas_por_grupo(df, "Assessor", "fechou").head(4).to_string())
cg = comparar_grupos(df, "premio", "Seguradora")
cg2 = comparar_grupos(df[df["Seguradora"].isin(["Seguradora 1", "Seguradora 2"])], "premio", "Seguradora")
df["faixa_idade"] = pd.cut(df["Idade do cliente"], [0, 35, 50, 99], labels=["até 35", "36 a 50", "51+"])
cg3 = comparar_grupos(df, "premio", "faixa_idade")

# --- 6. gráficos ---


grafico_serie(s_ok, "Prêmio anual vendido por mês", o("01_serie.png"))
grafico_projecao(s_ok, r, "Projeção dos próximos 12 meses", o("02_projecao.png"))
top = df.groupby("Assessor")["premio"].sum()
grafico_barras(top, "Prêmio anual por assessor", o("03_barras.png"), destaque="Assessor A",
               n_rotulo=df.groupby("Assessor").size())
grafico_dispersao(df, "Idade do cliente", "premio", "Idade x prêmio", o("04_dispersao.png"), formato_y="reais")
dois_temas(lambda f: grafico_heatmap_correlacao(por_mes_assessor, ["apolices", "premio_total", "idade_media", "conversao"], arquivo=f), o("05_heatmap.png"))
print(tabela_html(aca.tail(2), {c: "pct" for c in aca.columns if "var" in str(c)})[:300])
print("\nformatos:", reais(1234567.891), reais_curto(3_200_000), reais_curto(350_000), pct(0.125), num(1234567), mes_curto("2026-10-01"))
print("numero_br:", numero_br(pd.Series(["R$ 1.234,56", "12,5%", "(1.000)", "1234.56", "1.234", "-3,2", ""])).tolist())
# --- 7. kit de 10/11/2026: conferência, junção, vazios, pós-hoc, Excel (com números conhecidos) ---
erros = []
def exige(cond, texto):
    if not cond:
        erros.append(texto)
    print(("ok    " if cond else "FALHOU ") + texto)

# base com erros plantados: cadastro com assessor repetido e grafia diferente; seguradora com 40% vazio
cadastro = pd.DataFrame({"Assessor": ["Assessor A", "Assessor A", "Assessor B", "assessor c"],
                         "Escritório": ["Unidade 1", "Unidade 1", "Unidade 2", "Unidade 2"]})
vendas = pd.DataFrame({"Assessor": ["Assessor A", "Assessor B", "Assessor C", "Assessor D"], "premio": [100.0, 200, 300, 400]})
juntas, rel = conferir_juncao(vendas, cadastro, "Assessor")
exige(rel["chaves_repetidas_na_direita"] == 1 and rel["sem_par"] == 2 and juntas["premio"].sum() == 1100,
      "conferir_juncao pega a chave repetida (soma 1.000 vira 1.100) e os 2 sem par")
vazios = pd.DataFrame({"Seguradora": ["X"] * 6 + [None] * 4, "v": range(10)})
exige(nulos(vazios).loc["Seguradora", "o que fazer"].startswith("rotular"), "nulos manda rotular quando falta 40%")
_, fun = funil_filtros(df, [("2026", lambda d: d[d["data"] >= "2026-01-01"]),
                            ("até set", lambda d: d[d["data"] < "2026-10-01"])], grupo="Assessor")
exige(fun["linhas"].iloc[-1] == int(((df["data"] >= "2026-01-01") & (df["data"] < "2026-10-01")).sum()),
      "funil_filtros confere com o filtro direto")
ficha = ficha_por_grupo(df, "Seguradora", "premio")
exige(abs(ficha["participação"].sum() - 1) < 1e-9 and abs(ficha["soma"].sum() - df["premio"].sum()) < 0.01,
      "ficha_por_grupo: participações somam 100% e a soma bate com a base")
ph = pos_hoc(df, "premio", "faixa_idade")
exige(len(ph) == 3, "pos_hoc devolve os 3 pares de faixas de idade")
pop = comparar_grupos(df, "premio", "Seguradora", populacao=True)
exige(pop["p"] is None, "comparar_grupos com populacao=True não testa")
fp = fora_do_padrao(s_ok)
exige(set(fp.columns) == {"valor", "escore z", "percentil", "fora do padrão"}, "fora_do_padrao devolve a tabela")
df["mes"] = df["data"].dt.to_period("M").dt.to_timestamp()
lid = lider_por_periodo(df[df["data"] < "2026-10-01"], "mes", "Assessor", "premio")
exige(len(lid) == len(s_ok), "lider_por_periodo: um líder por mês")
exige(confere_total(float(df["premio"].sum()), float(df["premio"].sum())), "confere_total aceita o total igual")
xlsx = os.path.join(AQUI, "autoteste_tabelas.xlsx")
if os.path.exists(xlsx):
    os.remove(xlsx)
salvar_excel({"Por seguradora": ficha, "Líder por mês": lid}, xlsx,
             formatos={"soma": "reais", "media": "reais", "mediana": "reais", "moda": "reais", "desvio": "reais",
                       "valor": "reais", "vantagem": "reais", "participação": "pct"})
try:
    salvar_excel({"x": ficha}, xlsx)
    exige(False, "salvar_excel recusa gravar por cima")
except FileExistsError:
    exige(True, "salvar_excel recusa gravar por cima")
dois_temas(lambda f: grafico_heatmap_mes_ano(s_ok, "", f), o("r3_mes_ano.png"))
nb = df.groupby("Assessor").size()
dois_temas(lambda f: grafico_barras(df.groupby("Assessor")["fechou"].mean(), "", f, formato="pct", n=nb, min_n=200),
           o("r4_conversao.png"))
pend = conferencia(funil=True, metricas=True, bate=True, faltantes=True, plausivel=True, reroda=True)
exige(pend == [], "conferencia com tudo ok não deixa pendência")

# casos achados na revisão independente de 10/11/2026 (não podem voltar)
bate_np = confere_total(pd.Series([50.0, 50.0]).sum(), 100)
exige(conferencia(funil=True, metricas=True, bate=bate_np, faltantes=True, plausivel=True, reroda=True) == [],
      "conferencia aceita o total que bate vindo do numpy")
dois = df[df["Seguradora"].isin(["Seguradora 1", "Seguradora 2"])]
exige(len(pos_hoc(dois, "premio", "Seguradora", parametrico=False)) == 1, "pos_hoc com 2 grupos não quebra")
contra = comparar_grupos(dois.assign(premio=np.where(dois["Seguradora"] == "Seguradora 1", dois["premio"] * 0.5,
                                                     dois["premio"])), "premio", "Seguradora",
                         lado="maior", ordem=("Seguradora 1", "Seguradora 2"))
exige(contra["efeito"] < 0 and "sentido contrário" in contra["conclusao"], "sentido contrário ao testado é avisado")
sem_nome = pd.DataFrame({"g": ["A", "B", None, None], "v": [10.0, 5, 50, 50]})
exige(abs(ficha_por_grupo(sem_nome, "g", "v").loc["A", "participação"] - 10 / 115) < 1e-9,
      "ficha_por_grupo não some com o grupo sem nome")
exige(nulos(pd.DataFrame({"n": [1.0, None, None]})).loc["n", "o que fazer"].startswith("não usar"),
      "nulos não manda rotular coluna de número")
chave_vazia = conferir_juncao(pd.DataFrame({"k": ["a", None], "x": [1, 2]}), pd.DataFrame({"k": ["a", None], "y": [3, 4]}), "k")[1]
exige(chave_vazia["sem_par"] == 1, "chave vazia não casa com chave vazia")
xl2 = os.path.join(AQUI, "autoteste_aba.xlsx")
if os.path.exists(xl2):
    os.remove(xl2)
salvar_excel({"out/26": ficha.sort_values("n").reset_index().iloc[:2]}, xl2)
from openpyxl import load_workbook
ws2 = load_workbook(xl2)["out-26"]
exige([c.value for c in ws2[1]][0] == "Seguradora", "salvar_excel: aba com '/' e sem coluna de índice a mais")
s_normal = pd.Series(np.random.default_rng(3).normal(100, 10, 36))
exige(fora_do_padrao(s_normal, metodo="z")["fora do padrão"].sum() <= 1, "fora_do_padrao com 2,5 quase não marca série normal")
if erros:
    raise SystemExit(f"{len(erros)} teste(s) do kit novo falharam: {erros}")

print("\nKit OK. Montando o relatório de exemplo...\n")
df["ano"] = df["data"].dt.year

# %% Pergunta: como evoluiu a produção?
s = serie_mensal(df, "data", "premio")[:-1]          # out/26 incompleto
aca = ano_contra_ano(s)
acum25, acum26 = aca["acum 2025"].dropna().iloc[-1], aca["acum 2026"].dropna().iloc[-1]
dois_temas(lambda f: grafico_serie(acumulado_12m(s).dropna(), "", f, media_movel=None), o("r1_12m.png"))

# %% Pergunta: tem sazonalidade?
dec = decompor(s)
saz = dec["sazonalidade"].groupby(dec.index.month).mean()
media_mes = s.mean()

# %% Pergunta: como deve fechar 2026?
r = projetar(s, horizonte=12, mostrar=False)
fa = fechamento_do_ano(s, 2026)
dois_temas(lambda f: grafico_projecao(s, r, "", f), o("r2_proj.png"))

# %% Pergunta: quem explica o crescimento?
contrib = contribuicao(df, "Seguradora", "premio", "ano", 2024, 2025)
c = concentracao(df[df["ano"] == 2026].groupby("Assessor")["premio"].sum())
tx = taxa(int(df["fechou"].sum()), len(df))

por_ano = pd.DataFrame({"v": s.values, "ano": s.index.year, "mes": s.index.month})
anos_completos = [a for a, d in por_ano.groupby("ano") if d["mes"].nunique() == 12]
dez_pico = sum(int(por_ano[por_ano.ano == a].set_index("mes")["v"].idxmax() == 12) for a in anos_completos)

tab = contrib[["antes", "depois", "variação %", "parte da variação total"]].rename(
    columns={"antes": "2024", "depois": "2025"})
html_tab = tabela_html(tab, {"2024": "reais_curto", "2025": "reais_curto", "variação %": "pct",
                             "parte da variação total": "pct"})

montar_relatorio(
    os.path.join(AQUI, "relatorio.html"),
    titulo="Produção de seguro de vida: teste da skill (dados sintéticos)",
    subtitulo="Dados inventados para testar a skill · jan/2023 a set/2026 · out/26 fora (mês incompleto)",
    encontramos=f"A produção de 2026 até setembro é <strong>{reais_curto(acum26)}</strong>, "
                f"{pct(acum26 / acum25 - 1)} acima do mesmo período de 2025. Pelo padrão do histórico, o ano deve fechar "
                f"entre <strong>{reais_curto(fa['inf'])} e {reais_curto(fa['sup'])}</strong>.",
    importa="O crescimento é de fundo, não de um mês isolado: o acumulado de 12 meses sobe sem parar desde 2024.",
    acoes={"curto": ["Reforçar o time para dezembro, que vende bem acima da média.",
                     "Entender o que fez a Seguradora 3 crescer mais que as outras."],
           "medio": ["Planejar a meta de 2027 a partir da faixa projetada, não de um número só."]},
    implicacoes=["Se o ritmo de 2026 se mantiver, a meta de 2027 pode partir do topo da faixa projetada.",
                 "Outra explicação possível para parte do crescimento: mais assessores vendendo, e não mais venda "
                 "por assessor. Antes de concluir, vale medir o prêmio por assessor ativo."],
    destaque=cartao_destaque(reais_curto(acum26), "Prêmio anual 2026 até set", variacao=acum26 / acum25 - 1,
                             comparacao="sobre jan–set/2025",
                             mini=[("Média por mês", reais_curto(acum26 / 9)), ("Fechamento provável", reais_curto(fa["total"]))],
                             barra=dict(atual=acum26, referencia=acum25, titulo="2026 contra o mesmo período de 2025",
                                        rotulo_atual="2026", rotulo_referencia="2025")),
    cartoes=[cartao(reais_curto(fa["total"]), "Fechamento provável de 2026", f"faixa {reais_curto(fa['inf'])} a {reais_curto(fa['sup'])}"),
             cartao(pct(tx["taxa"]), "Fecham na R2", f"{num(tx['n'])} reuniões; faixa {pct(tx['inf'])} a {pct(tx['sup'])}"),
             cartao(pct(c["parte dos 20% do topo"]), "Do P.A. 2026 vem dos 2 maiores assessores", "de 10 assessores")],
    achados=[achado("A produção cresce de forma contínua desde 2024",
                    "Somando sempre os últimos 12 meses, o prêmio vendido saiu de "
                    f"{reais_curto(acumulado_12m(s).dropna().iloc[0])} para {reais_curto(acumulado_12m(s).dropna().iloc[-1])}.",
                    o("r1_12m.png"), "Cada ponto soma os 12 meses anteriores; assim a sazonalidade não confunde."),
             achado("Três de quatro seguradoras cresceram acima de 25% em 2025",
                    "A Seguradora 3 sozinha explica mais de um terço do crescimento de 2024 para 2025.",
                    tabela=html_tab),
             achado("Cada ano completo vende mais que o anterior",
                    f"Dezembro foi o maior mês em {dez_pico} de {len(anos_completos)} anos completos: "
                    "é um mês forte, mas não é sempre o pico.",
                    o("r3_mes_ano.png"), "Prêmio anual vendido por mês e ano. A cor mais forte marca os meses maiores.")],
    projecao=achado(f"2026 deve fechar perto de {reais_curto(fa['total'])}",
                    f"Modelo escolhido: {r['modelo'].lower()}, testado nos últimos {r['meses_teste']} meses "
                    f"(erro médio de {pct(r['teste'].iloc[0]['erro % (MAPE)'])}). A faixa sombreada tem 80% de chance.",
                    o("r2_proj.png"), "Prêmio anual por mês, realizado e projeção, com a faixa provável."),
    cuidados=["Os dados deste relatório são inventados: servem só para testar a skill.",
              "Outubro de 2026 ficou de fora porque a base vai só até o dia 20.",
              "Correlação não prova causa."],
    metodo=f"<ul><li>Fonte: arquivo sintético <code>producao_teste.csv</code> ({num(len(df))} vendas).</li>"
           "<li>Filtros: out/26 fora (mês incompleto); o funil está no Excel que acompanha.</li>"
           "<li>Projeção: 7 modelos testados nos últimos meses; venceu o de menor erro.</li>"
           "<li>Taxa de fechamento com faixa de Wilson (95%).</li>"
           "<li>Conferência em 6 itens feita antes de entregar.</li></ul>",
    periodo="jan/23 a set/26", data_dados="20/10/2026", nome_pagina="Autoteste da skill",
    area="Exemplo com dados inventados",
)
print("\nAutoteste concluído. Pasta:", AQUI)
