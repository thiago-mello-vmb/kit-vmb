"""Rotina mensal: <tema>. Para refazer, troque só o CONFIG e rode:

    ~/.venvs/kit-vmb/bin/python rotina.py

Copie este arquivo para a pasta da análise (~/Documents/Análises VMB/AAAA-MM-DD_tema/) junto com
rotina.md (o prompt de 4 partes). Ele refaz tudo de cima a baixo: lê, filtra com funil, calcula,
desenha nos dois modos, monta o relatório e o Excel e imprime a conferência em 6 itens.
Os blocos "# %%" marcam cada passo; adapte as contas do passo 3 à pergunta da rotina.
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.expanduser("~/.claude/skills/analise-de-dados-vmb/scripts"))
from analista import *  # noqa: E402,F403

# %% CONFIG: só isto muda de um mês para o outro
CONFIG = dict(
    tema="producao-mensal",
    arquivo="dados/base.csv",          # cópia local do dado; nunca o original
    inicio="2026-01-01",               # primeiro dia do período
    fim="2026-10-31",                  # último dia do período (o filtro usa "< dia seguinte")
    col_data="data", col_valor="premio", col_grupo="assessor",
    total_fonte=None,                  # total da tela do sistema ou da planilha oficial, para conferir
    min_n=30,                          # base mínima para entrar em ranking por taxa
)


def main(tema, arquivo, inicio, fim, col_data, col_valor, col_grupo, total_fonte, min_n):
    pasta = os.path.dirname(os.path.abspath(__file__))
    o = lambda n: os.path.join(pasta, "saidas", n)  # noqa: E731
    os.makedirs(os.path.join(pasta, "saidas"), exist_ok=True)
    rotulo = f"{inicio[:7]}_a_{fim[:7]}"

    # %% 1. Ler e conferir a leitura
    df = ler(os.path.join(pasta, arquivo))
    if not pd.api.types.is_datetime64_any_dtype(df[col_data]):
        df[col_data] = para_data(df[col_data])
    if not pd.api.types.is_numeric_dtype(df[col_valor]):
        df[col_valor] = numero_br(df[col_valor])
    # Tire aqui as colunas de cliente (nome, CPF, telefone, e-mail): a análise não precisa delas.
    nulos(df)

    # %% 2. Filtrar com funil (todo número sai daqui para baixo)
    dia_seguinte = pd.Timestamp(fim) + pd.Timedelta(days=1)
    df, funil = funil_filtros(df, [
        ("Período", lambda d: d[(d[col_data] >= inicio) & (d[col_data] < dia_seguinte)]),
    ], grupo=col_grupo, min_n=min_n)
    if df.empty:
        raise SystemExit("Nada no período. Confira o CONFIG.")

    # %% 3. Calcular (adapte à pergunta da rotina)
    s = serie_mensal(df, col_data, col_valor)
    ficha = ficha_por_grupo(df, col_grupo, col_valor, min_n=min_n)
    df["mes"] = df[col_data].dt.to_period("M").dt.to_timestamp()
    lideres = lider_por_periodo(df, "mes", col_grupo, col_valor)
    total = float(df[col_valor].sum())
    bate = confere_total(total, total_fonte, "total do período") if total_fonte else None

    # %% 4. Gráficos nos dois modos
    g1 = dois_temas(lambda f: grafico_serie(s, "", f), o("01_serie.png"))
    g2 = dois_temas(lambda f: grafico_barras(ficha["soma"], "", f, n_rotulo=ficha["n"]), o("02_grupos.png"))
    # Ranking por TAXA ou por média? Aí sim: grafico_barras(..., n=ficha["n"], min_n=min_n)

    # %% 5. Relatório (resumo escrito por último) e Excel
    montar_relatorio(
        os.path.join(pasta, f"relatorio_{rotulo}.html"),
        titulo="<conclusão em uma frase>", subtitulo="<fonte e data da leitura>",
        periodo=f"{mes_curto(inicio)} a {mes_curto(fim)}", data_dados="<dd/mm/aaaa>",
        destaque=cartao_destaque(reais_curto(total), "<métrica do período>"),
        cartoes=[cartao(num(len(df)), "registros no período")],
        achados=[achado("<título que é a conclusão>", "<números, n e comparação justa>", g1, "<o que o gráfico mostra>"),
                 achado("<título que é a conclusão>", "<números e n>", g2, "<o que o gráfico mostra>")],
        implicacoes=["<o que isso significa>", "<outra explicação possível>"],
        encontramos="<1 a 3 frases>", importa="<consequência para o negócio>",
        acoes={"curto": ["<ação com limiar>"], "medio": ["<ação dos próximos meses>"]},
        cuidados=["<o que os dados não permitem afirmar>"],
        metodo="<fonte, filtros com o funil, regra de cada métrica, testes>",
    )
    salvar_excel({"Por grupo": ficha, "Líder por mês": lideres, "Funil": funil},
                 os.path.join(pasta, f"{tema}_{rotulo}.xlsx"),
                 formatos={"soma": "reais", "media": "reais", "mediana": "reais", "valor": "reais",
                           "vantagem": "reais", "participação": "pct", "sobra do passo": "pct", "sobra do total": "pct"},
                 sobrescrever=True)   # rodar de novo o mesmo período regrava (o arquivo é desta rotina, sem fórmula)

    # %% 6. Conferência em 6 itens (o que não passar vai para "Cuidados ao ler")
    conferencia(funil=True, metricas=None, bate=bate, faltantes=None, plausivel=None, reroda=None)


if __name__ == "__main__":
    main(**CONFIG)
