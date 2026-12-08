"""Kit de funções da skill analise-de-dados-vmb (Kit VMB, VMB Invest).

Uso (sempre com o Python do ambiente isolado):

    ~/.venvs/kit-vmb/bin/python seu_script.py

    import sys, os
    sys.path.insert(0, os.path.expanduser("~/.claude/skills/analise-de-dados-vmb/scripts"))
    from analista import *

Funções principais
- ler(caminho)                    lê CSV/Excel brasileiro e confere a leitura
- perfil(df)                      uma linha por coluna: tipo, nulos, únicos, exemplos
- numero_br(serie)                "R$ 1.234,56" -> 1234.56
- serie_mensal(df, data, valor)   soma por mês, com aviso de mês incompleto
- ano_contra_ano(serie)           tabela mês x ano, variação e acumulado no ano
- acumulado_12m(serie)            soma móvel de 12 meses
- projetar(serie, horizonte)      testa modelos no passado, escolhe e projeta com faixa
- correlacoes(df, colunas)        pares com r, faixa de confiança, p, n e força
- correlacao_de_variacoes(a, b)   correlação de séries no tempo, sem a armadilha da tendência
- taxa(sucessos, n)               taxa com faixa de confiança (Wilson)
- comparar_grupos(df, valor, grupo)  escolhe o teste certo e mede o tamanho do efeito
- concentracao(serie)             quanto do total vem dos maiores
- contribuicao(df, grupo, valor, periodo, antes, depois)  quem explica a variação
- fechamento_do_ano(serie, ano)   realizado + projeção dos meses que faltam
- funil_filtros(df, etapas)       linhas que sobram a cada filtro e o menor n por grupo
- conferir_juncao(a, b, chave)    PROCV seguro: avisa chave repetida, linhas a mais e sem par
- nulos(df), rotular_nulos()      quanto falta por coluna e o que fazer, pela regra da skill
- descritiva(s), ficha_por_grupo()  n, média, mediana, moda, CV, assimetria e participação
- lider_por_periodo(df, ...)      quem liderou cada mês, com participação e vantagem
- pos_hoc(df, valor, grupo)       qual par de grupos difere (Games-Howell ou Mann-Whitney com Holm)
- fora_do_padrao(serie)           escore Z ou Tukey, com o percentil real
- confere_total(), conferencia()  total contra a fonte e a conferência em 6 itens antes de entregar
- salvar_excel(abas, caminho)     Excel formatado, sem gravar por cima de planilha com fórmula
- decompor(serie)                 tendência, sazonalidade e resto (24+ meses)
- img_base64(png), tabela_html(df) para montar o relatório em arquivo único
- cartao_destaque(), cartao(), achado(), montar_relatorio()  preenchem templates/relatorio.html,
                                  na moldura VMB, o visual do painel padrão (claro e escuro)
- estilo(tema), cor(nome), grafico_*()  gráficos no padrão VMB, com a paleta validada
                                  (grafico_serie com eventos, grafico_barras com min_n, grafico_heatmap_mes_ano)
- dois_temas(desenhar, arquivo)   grava o gráfico no modo claro e no escuro, para o relatório trocar junto
- reais(), reais_curto(), pct(), num()  números no formato brasileiro
"""
from __future__ import annotations

import csv
import io
import math
import os
import re
import warnings
from typing import Iterable, Optional

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=FutureWarning)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 160)

# ----------------------------------------------------------------------------
# Números e datas no formato brasileiro
# ----------------------------------------------------------------------------

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def reais(v, casas: int = 2) -> str:
    """1234.5 -> 'R$ 1.234,50'."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "-"
    s = f"{abs(v):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-R$ " if v < 0 else "R$ ") + s


def reais_curto(v) -> str:
    """3_200_000 -> 'R$ 3,2 mi'; 350_000 -> 'R$ 350 mil'."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "-"
    a = abs(v)
    sinal = "-" if v < 0 else ""
    if a >= 1e9:
        return f"{sinal}R$ {a / 1e9:.1f} bi".replace(".", ",")
    if a >= 1e6:
        return f"{sinal}R$ {a / 1e6:.1f} mi".replace(".", ",")
    if a >= 1e3:
        return f"{sinal}R$ {a / 1e3:.0f} mil"
    return f"{sinal}R$ {a:.0f}"


def pct(v, casas: int = 1) -> str:
    """0.1234 -> '12,3%'. Recebe fração, não percentual."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "-"
    return f"{v * 100:.{casas}f}%".replace(".", ",")


def num(v, casas: int = 0) -> str:
    """1234567 -> '1.234.567'."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "-"
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mes_curto(d) -> str:
    """Timestamp -> 'jan/25'."""
    d = pd.Timestamp(d)
    return f"{MESES[d.month - 1]}/{str(d.year)[2:]}"


def numero_br(s: pd.Series) -> pd.Series:
    """Converte texto em número no padrão brasileiro: 'R$ 1.234,56', '12,5%', '(1.000)'.

    Se o texto já usar ponto decimal (ex.: '1234.56'), também funciona.
    Percentual vira fração quando a célula tem '%'.
    """
    if pd.api.types.is_numeric_dtype(s):
        return s
    txt = s.astype(str).str.strip()
    eh_pct = txt.str.contains("%", regex=False)
    negativo = txt.str.match(r"^\(.*\)$") | txt.str.startswith("-")
    limpo = txt.str.replace(r"[^\d,.\-]", "", regex=True).str.lstrip("-")

    def conv(x: str):
        if x in ("", "nan", "None", ".", ","):
            return np.nan
        if "," in x and "." in x:
            # o último separador é o decimal
            if x.rfind(",") > x.rfind("."):
                x = x.replace(".", "").replace(",", ".")
            else:
                x = x.replace(",", "")
        elif "," in x:
            x = x.replace(".", "").replace(",", ".")
        elif x.count(".") > 1:
            x = x.replace(".", "")
        elif "." in x and len(x.split(".")[-1]) == 3 and len(x.split(".")[0]) <= 3:
            # '1.234' no padrão brasileiro é milhar
            x = x.replace(".", "")
        try:
            return float(x)
        except ValueError:
            return np.nan

    out = limpo.map(conv)
    out = out.where(~negativo, -out)
    out = out.where(~eh_pct, out / 100)
    return out


def para_data(s: pd.Series) -> pd.Series:
    """Converte texto em data, dia primeiro (padrão brasileiro). ISO também funciona."""
    if pd.api.types.is_datetime64_any_dtype(s):
        return s
    txt = s.astype(str).str.strip()
    if txt.str.match(r"^\d{4}-\d{2}$").mean() > 0.8:      # '2026-08' (ano-mês)
        return pd.to_datetime(txt, format="%Y-%m", errors="coerce")
    if txt.str.match(r"^\d{2}/\d{4}$").mean() > 0.8:      # '08/2026'
        return pd.to_datetime(txt, format="%m/%Y", errors="coerce")
    iso = txt.str.match(r"^\d{4}-\d{2}-\d{2}").mean() > 0.8
    return pd.to_datetime(txt, dayfirst=not iso, errors="coerce")


# ----------------------------------------------------------------------------
# Leitura e verificação
# ----------------------------------------------------------------------------

_MOJIBAKE = re.compile(r"Ã.|Â|�|\?\w")


def _detectar_csv(caminho: str):
    bruto = open(caminho, "rb").read(200_000)
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            amostra = bruto.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    try:
        sep = csv.Sniffer().sniff(amostra.split("\n", 20)[0] + "\n" + "\n".join(amostra.split("\n")[1:20]),
                                  delimiters=";,\t|").delimiter
    except csv.Error:
        primeira = amostra.split("\n", 1)[0]
        sep = max([";", ",", "\t", "|"], key=primeira.count)
    decimal = "," if sep == ";" else "."
    return enc, sep, decimal


def ler(caminho: str, aba=0, mostrar: bool = True, **kwargs) -> pd.DataFrame:
    """Lê CSV ou Excel e já faz a verificação da leitura.

    - CSV: detecta encoding, separador e decimal (`;` costuma vir com `,` decimal).
    - Excel: lê a aba indicada (padrão: a primeira) e lista as outras abas.
    Qualquer parâmetro do pandas pode ser passado em kwargs para corrigir a leitura.
    """
    ext = os.path.splitext(caminho)[1].lower()
    if ext in (".xlsx", ".xlsm", ".xls"):
        abas = pd.ExcelFile(caminho).sheet_names
        df = pd.read_excel(caminho, sheet_name=aba, **kwargs)
        info = f"Excel, aba {aba!r} de {abas}"
    elif ext == ".parquet":
        df = pd.read_parquet(caminho, **kwargs)
        info = "Parquet"
    elif ext == ".json":
        df = pd.read_json(caminho, **kwargs)
        info = "JSON"
    else:
        enc, sep, dec = _detectar_csv(caminho)
        params = dict(encoding=enc, sep=sep, decimal=dec, thousands="." if dec == "," else None)
        params.update(kwargs)
        df = pd.read_csv(caminho, **params)
        info = f"CSV, encoding={params['encoding']}, sep={params['sep']!r}, decimal={params['decimal']!r}"
    df.columns = [str(c).strip() for c in df.columns]
    if mostrar:
        print(f"Arquivo: {os.path.basename(caminho)}  ({info})")
        verificar_leitura(df)
    return df


def verificar_leitura(df: pd.DataFrame) -> list:
    """Mostra forma, tipos e amostra e aponta sinais de leitura errada. Retorna a lista de alertas."""
    alertas = []
    if df.shape[1] == 1:
        alertas.append("Só 1 coluna: o separador deve estar errado (tente sep=';' ou sep=',').")
    texto = df.select_dtypes(include="object")
    for c in list(texto.columns)[:60]:
        amostra = texto[c].dropna().astype(str).head(300)
        if amostra.str.contains(_MOJIBAKE).mean() > 0.05:
            alertas.append(f"'{c}': acentos quebrados (encoding). Tente encoding='latin-1' ou 'utf-8'.")
        if not len(amostra):
            continue
        if amostra.str.match(r"^\d{1,4}[/-]\d{1,2}[/-]\d{1,4}").mean() > 0.9:
            alertas.append(f"'{c}': parece data guardada como texto. Use para_data(df['{c}']).")
        elif amostra.str.match(r"^\s*\(?-?\s*(R\$)?\s*-?[\d.,]+\s*%?\)?\s*$").mean() > 0.9:
            alertas.append(f"'{c}': parece número guardado como texto. Use numero_br(df['{c}']).")
    sem_nome = [c for c in df.columns if c.startswith("Unnamed")]
    if sem_nome:
        alertas.append(f"Colunas sem nome {sem_nome[:5]}: linha de título antes do cabeçalho (skiprows) ou separador sobrando.")
    dup = int(df.duplicated().sum())
    if dup:
        alertas.append(f"{dup} linhas duplicadas por inteiro. Confirme se é erro antes de remover.")
    print(f"Linhas x colunas: {df.shape[0]} x {df.shape[1]}")
    print(df.dtypes.to_frame("tipo").T.to_string())
    print(df.head(5).to_string())
    print("\nAlertas:" if alertas else "\nLeitura sem alertas.")
    for a in alertas:
        print(" -", a)
    return alertas


def perfil(df: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por coluna: tipo, preenchidos, % nulos, únicos, exemplos e, se numérica, mín/mediana/máx."""
    linhas = []
    for c in df.columns:
        s = df[c]
        d = {
            "coluna": c,
            "tipo": str(s.dtype),
            "preenchidos": int(s.notna().sum()),
            "% nulos": round(s.isna().mean() * 100, 1),
            "únicos": int(s.nunique(dropna=True)),
            "exemplos": ", ".join(map(str, s.dropna().astype(str).value_counts().head(3).index))[:60],
        }
        if pd.api.types.is_numeric_dtype(s) and s.notna().any():
            d.update({"mín": s.min(), "mediana": s.median(), "máx": s.max(), "soma": s.sum()})
        elif pd.api.types.is_datetime64_any_dtype(s):
            d.update({"mín": s.min(), "máx": s.max()})
        linhas.append(d)
    return pd.DataFrame(linhas).set_index("coluna")


# ----------------------------------------------------------------------------
# Séries no tempo: tendência, sazonalidade, comparação com o ano anterior
# ----------------------------------------------------------------------------

def serie_mensal(df: pd.DataFrame, col_data: str, col_valor: Optional[str] = None,
                 agg: str = "sum", mostrar: bool = True) -> pd.Series:
    """Agrega por mês (contagem se col_valor=None). Preenche meses sem movimento com 0.

    Avisa quando o primeiro ou o último mês parecem incompletos (poucos dias com dado),
    porque mês incompleto parece queda e estraga tendência e projeção.
    """
    datas = para_data(df[col_data])
    base = df.assign(_data=datas).dropna(subset=["_data"])
    grupo = base.groupby(pd.Grouper(key="_data", freq="MS"))
    s = grupo.size() if col_valor is None else grupo[col_valor].agg(agg)
    s = s.asfreq("MS", fill_value=0).astype(float)
    s.index.name = "mês"
    s.name = col_valor or "quantidade"
    if mostrar and len(s):
        ult, prim = base["_data"].max(), base["_data"].min()
        if ult.day < pd.Timestamp(ult).days_in_month - 2:
            print(f"Aviso: o último mês ({mes_curto(ult)}) vai só até o dia {ult.day}. "
                  "Trate como incompleto: tire da tendência ou compare só os mesmos dias.")
        if prim.day > 3:
            print(f"Aviso: o primeiro mês ({mes_curto(prim)}) começa no dia {prim.day}: pode estar incompleto.")
    return s


def ano_contra_ano(s: pd.Series) -> pd.DataFrame:
    """Tabela mês x ano, com a variação do último ano contra o anterior, mês a mês e no acumulado do ano."""
    t = s.to_frame("v").assign(ano=s.index.year, mes=s.index.month)
    tab = t.pivot_table(index="mes", columns="ano", values="v", aggfunc="sum")
    tab.index = [MESES[m - 1] for m in tab.index]
    anos = list(tab.columns)
    if len(anos) >= 2:
        a, b = anos[-2], anos[-1]
        tab[f"var {b}/{a}"] = tab[b] / tab[a] - 1
        acum = tab[[a, b]].copy()
        meses_b = tab[b].notna()
        tab[f"acum {a}"] = acum[a].where(meses_b).cumsum()
        tab[f"acum {b}"] = acum[b].cumsum()
        tab[f"var acum {b}/{a}"] = tab[f"acum {b}"] / tab[f"acum {a}"] - 1
    return tab


def acumulado_12m(s: pd.Series) -> pd.Series:
    """Soma móvel de 12 meses: tira a sazonalidade e mostra a tendência de fundo."""
    return s.rolling(12, min_periods=12).sum().rename("acumulado 12 meses")


def _mape(real, prev):
    real, prev = np.asarray(real, float), np.asarray(prev, float)
    ok = real != 0
    return float(np.mean(np.abs((real[ok] - prev[ok]) / real[ok]))) if ok.any() else np.nan


def _modelos_disponiveis(n: int):
    mods = ["Repetir o último mês", "Média dos últimos 3 meses", "Tendência linear"]
    if n >= 24:
        mods += ["Mesmo mês do ano anterior", "Tendência + sazonalidade (regressão)",
                 "Holt-Winters (tendência amortecida + sazonalidade)"]
    if n >= 10:
        mods += ["Holt (tendência amortecida)"]
    return mods


def _prever(y: pd.Series, modelo: str, h: int, alpha: float = 0.2):
    """Retorna DataFrame com previsto, inf e sup (faixa de 1-alpha) para h meses à frente."""
    from scipy import stats
    idx = pd.date_range(y.index[-1] + pd.offsets.MonthBegin(1), periods=h, freq="MS")
    z = stats.norm.ppf(1 - alpha / 2)
    yv = y.values.astype(float)
    n = len(yv)
    if modelo == "Repetir o último mês":
        sd = np.std(np.diff(yv), ddof=1) if n > 2 else 0
        prev = np.repeat(yv[-1], h)
        larg = z * sd * np.sqrt(np.arange(1, h + 1))
    elif modelo == "Média dos últimos 3 meses":
        m = yv[-3:].mean()
        sd = pd.Series(yv).rolling(3).mean().shift(1).sub(pd.Series(yv)).std()
        prev = np.repeat(m, h)
        larg = z * (sd if not np.isnan(sd) else 0) * np.sqrt(np.arange(1, h + 1))
    elif modelo == "Mesmo mês do ano anterior":
        res = yv[12:] - yv[:-12]
        sd = np.std(res, ddof=1)
        prev = np.array([yv[n - 12 + (k % 12)] for k in range(h)])
        larg = z * sd * np.sqrt(np.floor(np.arange(h) / 12) + 1)
    elif modelo in ("Tendência linear", "Tendência + sazonalidade (regressão)"):
        import statsmodels.api as sm
        t = np.arange(n)
        tf = np.arange(n, n + h)

        def matriz(tt, datas):
            X = pd.DataFrame({"t": tt})
            if modelo != "Tendência linear":
                meses = pd.get_dummies(pd.Index(datas).month, prefix="m", drop_first=True).astype(float)
                meses = meses.reindex(columns=[f"m_{k}" for k in range(2, 13)], fill_value=0.0)
                X = pd.concat([X, meses.reset_index(drop=True)], axis=1)
            return sm.add_constant(X, has_constant="add")

        fit = sm.OLS(yv, matriz(t, y.index)).fit()
        p = fit.get_prediction(matriz(tf, idx)).summary_frame(alpha=alpha)
        prev = p["mean"].values
        inf, sup = p["obs_ci_lower"].values, p["obs_ci_upper"].values
        return pd.DataFrame({"previsto": prev, "inf": inf, "sup": sup}, index=idx)
    elif modelo.startswith("Holt"):
        from statsmodels.tsa.exponential_smoothing.ets import ETSModel
        yy = y.asfreq("MS")
        sazonal = "add" if "sazonalidade" in modelo else None
        mod = ETSModel(yy, error="add", trend="add", damped_trend=True, seasonal=sazonal,
                       seasonal_periods=12 if sazonal else None)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = mod.fit(disp=False, maxiter=2000)
            p = fit.get_prediction(start=n, end=n + h - 1).summary_frame(alpha=alpha)
        return pd.DataFrame({"previsto": p["mean"].values, "inf": p["pi_lower"].values,
                             "sup": p["pi_upper"].values}, index=idx)
    else:
        raise ValueError(modelo)
    return pd.DataFrame({"previsto": prev, "inf": prev - larg, "sup": prev + larg}, index=idx)


def projetar(s: pd.Series, horizonte: int = 12, teste: Optional[int] = None,
             faixa: float = 0.8, nao_negativo: bool = True, mostrar: bool = True) -> dict:
    """Projeta uma série mensal com o modelo que melhor acertou o passado.

    1. Separa os últimos `teste` meses (padrão: até 12, no mínimo 3) e finge que não os conhece.
    2. Cada modelo prevê esses meses; mede o erro médio (MAE) e o erro percentual (MAPE).
    3. Escolhe o de menor erro e refaz com a série inteira, projetando `horizonte` meses
       com uma faixa de `faixa` (80% por padrão) em vez de um número só.

    Regras: tire antes os meses incompletos. Com menos de 24 meses não dá para medir
    sazonalidade; com menos de 12, a projeção é só indicativa.
    Retorna dict com 'teste' (placar dos modelos), 'modelo', 'projecao' e 'avisos'.
    """
    y = s.dropna().astype(float).asfreq("MS")
    n = len(y)
    avisos = []
    if n < 12:
        avisos.append(f"Só {n} meses de histórico: a projeção é indicativa, não dá para medir sazonalidade.")
    elif n < 24:
        avisos.append(f"{n} meses de histórico: menos de 2 anos, os modelos com sazonalidade ficaram de fora.")
    if horizonte > max(3, n // 2):
        avisos.append(f"Horizonte de {horizonte} meses é longo para {n} meses de história; confie mais nos primeiros meses.")
    k = teste or int(min(12, max(3, n // 4)))
    treino, valid = y.iloc[:-k], y.iloc[-k:]
    placar = []
    for m in _modelos_disponiveis(len(treino)):
        try:
            p = _prever(treino, m, k)["previsto"].values
            placar.append({"modelo": m, "erro médio (MAE)": float(np.mean(np.abs(valid.values - p))),
                           "erro % (MAPE)": _mape(valid.values, p)})
        except Exception as e:  # modelo que não converge sai do páreo
            avisos.append(f"{m}: não rodou ({type(e).__name__}).")
    placar = pd.DataFrame(placar).sort_values("erro médio (MAE)").reset_index(drop=True)
    melhor = placar.iloc[0]["modelo"]
    ingenuos = placar[placar["modelo"].isin(["Repetir o último mês", "Mesmo mês do ano anterior"])]
    if len(ingenuos) and melhor not in ingenuos["modelo"].values:
        ganho = 1 - placar.iloc[0]["erro médio (MAE)"] / ingenuos["erro médio (MAE)"].min()
        if ganho < 0.1:
            avisos.append("O modelo escolhido acerta pouco mais que uma regra simples: trate a projeção com cautela.")
    proj = _prever(y, melhor, horizonte, alpha=1 - faixa)
    if nao_negativo:
        proj = proj.clip(lower=0)
    proj.index.name = "mês"
    if mostrar:
        print(f"Teste nos últimos {k} meses (o modelo não os viu):")
        print(placar.assign(**{"erro % (MAPE)": placar["erro % (MAPE)"].map(pct)}).to_string(index=False))
        print(f"\nEscolhido: {melhor}. Faixa de {int(faixa * 100)}% de confiança.")
        for a in avisos:
            print("Aviso:", a)
    return {"teste": placar, "modelo": melhor, "projecao": proj, "avisos": avisos, "meses_teste": k}


def fechamento_do_ano(s: pd.Series, ano: int, faixa: float = 0.8) -> dict:
    """Quanto o ano deve fechar: realizado até o último mês + projeção dos meses que faltam."""
    y = s.dropna()
    real = y[y.index.year == ano]
    faltam = 12 - len(real)
    if faltam <= 0:
        return {"realizado": real.sum(), "projetado": 0.0, "total": real.sum(), "inf": real.sum(), "sup": real.sum()}
    r = projetar(y, horizonte=faltam, faixa=faixa, mostrar=False)
    p = r["projecao"]
    return {"realizado": float(real.sum()), "projetado": float(p["previsto"].sum()),
            "total": float(real.sum() + p["previsto"].sum()),
            # soma das faixas mensais é conservadora (faixa real do total é mais estreita)
            "inf": float(real.sum() + p["inf"].sum()), "sup": float(real.sum() + p["sup"].sum()),
            "modelo": r["modelo"], "avisos": r["avisos"]}


def decompor(s: pd.Series):
    """Separa tendência, sazonalidade e resto (STL). Precisa de pelo menos 24 meses."""
    from statsmodels.tsa.seasonal import STL
    y = s.dropna().astype(float).asfreq("MS")
    if len(y) < 24:
        raise ValueError("Precisa de pelo menos 24 meses para separar a sazonalidade.")
    r = STL(y, period=12, robust=True).fit()
    forca_saz = max(0.0, 1 - np.var(r.resid) / np.var(r.resid + r.seasonal))
    forca_tend = max(0.0, 1 - np.var(r.resid) / np.var(r.resid + r.trend))
    print(f"Força da sazonalidade: {pct(forca_saz, 0)}  |  força da tendência: {pct(forca_tend, 0)}  "
          "(acima de ~60% é marcante)")
    return pd.DataFrame({"original": y, "tendência": r.trend, "sazonalidade": r.seasonal, "resto": r.resid})


# ----------------------------------------------------------------------------
# Correlação, taxas e comparação de grupos
# ----------------------------------------------------------------------------

def forca(r: float) -> str:
    a = abs(r)
    if a < 0.1:
        return "nenhuma"
    if a < 0.3:
        return "fraca"
    if a < 0.5:
        return "moderada"
    if a < 0.7:
        return "forte"
    return "muito forte"


def correlacoes(df: pd.DataFrame, colunas: Optional[Iterable[str]] = None, metodo: str = "spearman",
                min_n: int = 20) -> pd.DataFrame:
    """Todos os pares de colunas numéricas: r, faixa de 95%, p, n e força, do mais forte ao mais fraco.

    Spearman (padrão) aguenta valores extremos e relação que não é reta; use 'pearson' para relação linear
    sem extremos. Lembre: correlação não é causa.
    """
    import pingouin as pg
    cols = list(colunas) if colunas else list(df.select_dtypes("number").columns)
    r = pg.pairwise_corr(df, columns=cols, method=metodo)
    out = r[["X", "Y", "n", "r", "CI95%", "p-unc"]].rename(columns={"CI95%": "faixa 95%", "p-unc": "p"})
    out["força"] = out["r"].map(forca)
    out["direção"] = np.where(out["r"] > 0, "andam juntas", "uma sobe, a outra desce")
    out["confiável?"] = np.where((out["n"] >= min_n) & (out["p"] < 0.05), "sim", "não (pouco dado ou acaso)")
    return out.reindex(out["r"].abs().sort_values(ascending=False).index).reset_index(drop=True)


def correlacao_de_variacoes(a: pd.Series, b: pd.Series, metodo: str = "spearman", defasagens=range(0, 4)):
    """Correlação entre duas séries no tempo usando a variação mês a mês, não o nível.

    Duas séries que crescem no tempo sempre parecem correlacionadas (correlação espúria).
    Comparar as variações tira a tendência comum. Também testa defasagem: b mexe k meses depois de a?
    """
    da, db = a.pct_change().replace([np.inf, -np.inf], np.nan), b.pct_change().replace([np.inf, -np.inf], np.nan)
    nivel = a.corr(b, method=metodo)
    linhas = []
    for k in defasagens:
        par = pd.concat([da, db.shift(-k)], axis=1).dropna()
        linhas.append({"b depois de a (meses)": k, "r das variações": par.iloc[:, 0].corr(par.iloc[:, 1], method=metodo),
                       "n": len(par)})
    t = pd.DataFrame(linhas)
    t["força"] = t["r das variações"].map(forca)
    print(f"Correlação dos níveis (enganosa se as duas crescem): {nivel:.2f}")
    return t


def taxa(sucessos: int, n: int, confianca: float = 0.95) -> dict:
    """Taxa com faixa de confiança de Wilson. Ex.: conversão 30 de 100 -> 30% (faixa 22% a 40%)."""
    from statsmodels.stats.proportion import proportion_confint
    if n == 0:
        return {"taxa": np.nan, "inf": np.nan, "sup": np.nan, "n": 0, "texto": "sem base"}
    inf, sup = proportion_confint(sucessos, n, alpha=1 - confianca, method="wilson")
    t = sucessos / n
    return {"taxa": t, "inf": inf, "sup": sup, "n": n,
            "texto": f"{pct(t)} ({sucessos} de {n}; faixa de {pct(inf)} a {pct(sup)})"}


def taxas_por_grupo(df: pd.DataFrame, grupo: str, col_sucesso: str, min_n: int = 30) -> pd.DataFrame:
    """Taxa (média de uma coluna 0/1 ou True/False) por grupo, com n e faixa de Wilson. Marca grupos pequenos."""
    linhas = []
    for g, d in df.groupby(grupo):
        s = d[col_sucesso].astype(float)
        r = taxa(int(s.sum()), int(s.notna().sum()))
        linhas.append({grupo: g, "n": r["n"], "taxa": r["taxa"], "inf": r["inf"], "sup": r["sup"],
                       "base pequena": r["n"] < min_n})
    return pd.DataFrame(linhas).sort_values("taxa", ascending=False).reset_index(drop=True)


def comparar_grupos(df: pd.DataFrame, valor: str, grupo: str, pareado: bool = False, lado: str = "dois",
                    ordem: Optional[tuple] = None, populacao: bool = False) -> dict:
    """Os grupos são diferentes de verdade? Escolhe o teste e mede o tamanho do efeito.

    2 grupos: t de Welch se os dois parecem normais (ou n >= 30 em cada), senão Mann-Whitney.
    3+ grupos: ANOVA de Welch ou Kruskal-Wallis; se der diferença, rode pos_hoc() para saber qual par difere.
    Sempre informa n, mediana e tamanho do efeito, porque "estatisticamente diferente" não quer dizer
    "diferente o bastante para importar".
    lado: "dois" (padrão), "maior" ou "menor", com ordem=(grupo_a, grupo_b): testa só se A é maior (ou menor)
        que B. A direção se decide ANTES de ver os dados; na dúvida, fique com "dois".
    populacao=True: os dados são a população inteira (todas as apólices, todos os assessores) E a pergunta é só
        descrever o que aconteceu ("quanto cada seguradora vendeu no período"). Aí a diferença observada já é a
        real: mostra a descritiva e não faz teste. Pergunta sobre o processo ou o futuro ("quem converte melhor",
        "vai continuar assim") trata os dados como amostra do processo: use o teste e mostre o n.
    """
    import pingouin as pg
    d = df[[valor, grupo]].dropna()
    grupos = d.groupby(grupo)[valor]
    resumo = grupos.agg(n="size", media="mean", mediana="median", desvio="std")
    if populacao:
        print(resumo.to_string())
        print("\nPopulação inteira, só para descrever o período: a diferença acima já é a real. Sem teste nem "
              "p-valor; mostre a diferença em R$ ou em pontos e o n. Se a pergunta for sobre o processo ou o "
              "futuro, rode sem populacao=True.")
        return {"resumo": resumo, "teste": None, "p": None, "efeito": None, "tamanho_efeito": None,
                "conclusao": "população inteira: descritiva basta"}
    if lado not in ("dois", "maior", "menor"):
        raise ValueError("lado deve ser 'dois', 'maior' ou 'menor'")
    alternativa = {"dois": "two-sided", "maior": "greater", "menor": "less"}[lado]
    normal = all(len(v) >= 30 or (len(v) >= 3 and pg.normality(v)["pval"].iloc[0] > 0.05) for _, v in grupos)
    k = d[grupo].nunique()
    if k < 2:
        raise ValueError("Precisa de pelo menos 2 grupos.")
    if lado != "dois" and (k != 2 or not ordem):
        raise ValueError("Teste num sentido só: use 2 grupos e diga a ordem, ordem=(grupo_a, grupo_b).")
    if ordem:
        faltam = [g for g in ordem if g not in set(d[grupo])]
        if faltam:
            raise ValueError(f"Grupo(s) da ordem não existem na coluna '{grupo}': {faltam}")
    if k == 2:
        if ordem:
            a, b = d.loc[d[grupo] == ordem[0], valor].values, d.loc[d[grupo] == ordem[1], valor].values
        else:
            a, b = [v.values for _, v in grupos]
        if normal:
            t = pg.ttest(a, b, paired=pareado, correction=True, alternative=alternativa)
            teste, p, efeito = ("t pareado" if pareado else "t de Welch"), float(t["p-val"].iloc[0]), float(t["cohen-d"].iloc[0])
            nome_ef, faixas = "d de Cohen", (0.2, 0.5, 0.8)
        else:
            t = pg.wilcoxon(a, b, alternative=alternativa) if pareado else pg.mwu(a, b, alternative=alternativa)
            teste = "Wilcoxon" if pareado else "Mann-Whitney"
            p, efeito = float(t["p-val"].iloc[0]), float(t["RBC"].iloc[0])
            nome_ef, faixas = "correlação bisserial de postos", (0.1, 0.3, 0.5)
    else:
        if normal:
            t = pg.welch_anova(data=d, dv=valor, between=grupo)
            teste, p, efeito = "ANOVA de Welch", float(t["p-unc"].iloc[0]), float(t["np2"].iloc[0])
            nome_ef, faixas = "eta² (parte da variação explicada pelo grupo)", (0.01, 0.06, 0.14)
        else:
            t = pg.kruskal(data=d, dv=valor, between=grupo)
            H = float(t["H"].iloc[0])
            teste, p = "Kruskal-Wallis", float(t["p-unc"].iloc[0])
            efeito = max(0.0, (H - k + 1) / (len(d) - k))
            nome_ef, faixas = "épsilon² (parte da variação explicada pelo grupo)", (0.01, 0.06, 0.14)
    if k == 2:                                  # efeito com sinal: positivo quando o 1º grupo é maior
        centro = np.mean if normal else np.median
        efeito = abs(efeito) * (1 if centro(a) >= centro(b) else -1)
    a = abs(efeito)
    tamanho = "desprezível" if a < faixas[0] else "pequeno" if a < faixas[1] else "médio" if a < faixas[2] else "grande"
    conclusao = ("diferença real" if p < 0.05 else "não dá para afirmar diferença (pode ser acaso)")
    if lado != "dois":
        conclusao += f" (teste num sentido só: {ordem[0]} {'maior' if lado == 'maior' else 'menor'} que {ordem[1]})"
        if (lado == "maior" and efeito < 0) or (lado == "menor" and efeito > 0):
            conclusao += ". Atenção: a diferença vai no sentido contrário ao testado"
    print(resumo.to_string())
    print(f"\nTeste: {teste} | p = {p:.4f} -> {conclusao} | efeito ({nome_ef}) = {efeito:.2f}: {tamanho}")
    return {"resumo": resumo, "teste": teste, "p": p, "efeito": efeito, "tamanho_efeito": tamanho,
            "conclusao": conclusao}


# ----------------------------------------------------------------------------
# O que explica o resultado: concentração e contribuição
# ----------------------------------------------------------------------------

def concentracao(s: pd.Series) -> dict:
    """Quanto do total vem dos maiores (ex.: P.A. por assessor). Mostra o maior, os 10% e 20% do topo
    e quantos itens fazem 80% do total."""
    v = s.dropna().sort_values(ascending=False)
    tot = v.sum()
    n = len(v)
    acum = v.cumsum() / tot
    k10, k20 = max(1, math.ceil(n * 0.1)), max(1, math.ceil(n * 0.2))
    r = {"n": n, "total": tot, "maior": v.index[0], "parte do maior": v.iloc[0] / tot,
         "parte dos 10% do topo": v.iloc[:k10].sum() / tot, "parte dos 20% do topo": v.iloc[:k20].sum() / tot,
         "itens para 80% do total": int((acum < 0.8).sum() + 1)}
    print(f"{n} itens. O maior ({v.index[0]}) tem {pct(r['parte do maior'])}; os 10% do topo ({k10}) têm "
          f"{pct(r['parte dos 10% do topo'])}; os 20% do topo ({k20}) têm {pct(r['parte dos 20% do topo'])}; "
          f"{r['itens para 80% do total']} itens fazem 80% do total.")
    return r


def contribuicao(df: pd.DataFrame, grupo: str, valor: str, col_periodo: str, antes, depois) -> pd.DataFrame:
    """Quem explica a variação entre dois períodos? Para cada grupo: valor antes, depois, variação em R$,
    variação % e que parte da variação total ele explica (soma 100%).

    col_periodo pode ser o ano, o trimestre ou qualquer coluna de período; antes/depois são os valores dela.
    """
    t = df[df[col_periodo].isin([antes, depois])].pivot_table(index=grupo, columns=col_periodo, values=valor,
                                                               aggfunc="sum", fill_value=0)
    t = t.reindex(columns=[antes, depois], fill_value=0)
    t.columns = ["antes", "depois"]
    t["variação"] = t["depois"] - t["antes"]
    t["variação %"] = np.where(t["antes"] > 0, t["depois"] / t["antes"].replace(0, np.nan) - 1, np.nan)
    delta = t["variação"].sum()
    t["parte da variação total"] = t["variação"] / delta if delta else np.nan
    t = t.reindex(t["variação"].abs().sort_values(ascending=False).index)
    print(f"Total: {reais_curto(t['antes'].sum())} -> {reais_curto(t['depois'].sum())} "
          f"({pct(t['depois'].sum() / t['antes'].sum() - 1) if t['antes'].sum() else '-'})")
    return t


# ----------------------------------------------------------------------------
# Conferência antes de concluir: funil de filtros, junção segura, nulos e a conferência em 6 itens
# (método tirado dos cursos da Asimov: Análise de dados com IA, Python para dados, Pandas e SQL,
# Python para usuários de Excel e Relatório profissional)
# ----------------------------------------------------------------------------

def funil_filtros(df: pd.DataFrame, etapas: list, grupo: Optional[str] = None, min_n: int = 30,
                  mostrar: bool = True):
    """Aplica os filtros em ordem e mostra quantas linhas sobram a cada passo.

    etapas: lista de (rótulo, função); a função recebe o DataFrame e devolve o filtrado.
        df2, funil = funil_filtros(df, [
            ("Só aprovadas", lambda d: d[d["status"] == "Aprovada"]),
            ("jan a out/26", lambda d: d[(d["data"] >= "2026-01-01") & (d["data"] < "2026-11-01")]),
        ], grupo="assessor")
    Devolve (df_filtrado, tabela). Com `grupo`, mostra o menor n entre os grupos e conta os que ficaram
    abaixo de min_n (esses não entram em ranking por taxa). Um passo que zera ou corta quase tudo
    quase sempre é filtro errado: confira antes de seguir.
    """
    linhas = [{"etapa": "Base lida", "linhas": len(df), "sobra do passo": 1.0, "sobra do total": 1.0}]
    atual, total = df, max(len(df), 1)
    for rotulo, filtro in etapas:
        antes = len(atual)
        atual = filtro(atual)
        linhas.append({"etapa": rotulo, "linhas": len(atual),
                       "sobra do passo": (len(atual) / antes) if antes else 0.0,
                       "sobra do total": len(atual) / total})
    tab = pd.DataFrame(linhas).set_index("etapa")
    if mostrar:
        t = tab.copy()
        t["linhas"] = t["linhas"].map(num)
        t["sobra do passo"] = t["sobra do passo"].map(pct)
        t["sobra do total"] = t["sobra do total"].map(pct)
        print(t.to_string())
    if len(atual) == 0:
        print("Atenção: nenhum registro sobrou. Confira os filtros antes de seguir.")
    elif len(tab) > 1 and tab["sobra do passo"].iloc[1:].min() < 0.05:
        print("Atenção: um passo deixou menos de 5% das linhas. Confirme que o filtro está certo.")
    if grupo is not None and len(atual):
        n = atual[grupo].value_counts()
        pequenos = n[n < min_n]
        print(f"Menor grupo em '{grupo}': {n.idxmin()} com n = {num(n.min())} ({len(n)} grupos).")
        if len(pequenos):
            print(f"{len(pequenos)} grupo(s) com menos de {min_n} casos: mostre o n e não ranqueie por taxa.")
        tab.attrs["n_por_grupo"] = n
    return atual, tab


def _mascara(v) -> str:
    s = str(v)
    return s if len(s) <= 2 else f"{s[:2]}… ({len(s)} caracteres)"


def conferir_juncao(esquerda: pd.DataFrame, direita: pd.DataFrame, chave, how: str = "left",
                    exemplos: int = 3, sufixos=("", "_dir"), mascarar: bool = True):
    """PROCV seguro: junta duas tabelas e diz se a junção perdeu, inflou ou deixou linhas sem par.

    - Chave repetida na tabela da direita duplica linhas da esquerda e infla as somas: avisa e mostra.
    - Com how="left" (o padrão), nenhuma linha da esquerda some; as que não acharam par ficam vazias e são contadas.
    - Linhas sem par quase sempre são grafia diferente ("SEGURADORA ALFA" x "Seguradora Alfa S.A."): faça um de-para.
    - Chave vazia não casa com nada (o pandas casaria vazio com vazio): conta como sem par.
    Os exemplos de chave saem mascarados (podem ser nome ou CPF de cliente); mascarar=False só se a chave
    não identificar ninguém. Nunca vão ao relatório. Devolve (juntada, relatorio).
    """
    chaves = [chave] if isinstance(chave, str) else list(chave)
    for c in chaves:
        if esquerda[c].dtype != direita[c].dtype:
            print(f"Atenção: a chave '{c}' tem tipos diferentes ({esquerda[c].dtype} x {direita[c].dtype}). "
                  "Converta antes (número x texto não casa).")
    vazia_e = esquerda[chaves].isna().any(axis=1)
    vazia_d = direita[chaves].isna().any(axis=1)
    e_ok, d_ok = esquerda[~vazia_e], direita[~vazia_d]
    rep = d_ok[d_ok.duplicated(chaves, keep=False)][chaves].drop_duplicates()
    diag = e_ok[chaves].merge(d_ok[chaves].drop_duplicates(), on=chaves, how="left", indicator=True)
    sem_par = int((diag["_merge"] == "left_only").sum()) + int(vazia_e.sum())
    j = e_ok.merge(d_ok, on=chaves, how=how, suffixes=sufixos)
    if how in ("left", "outer") and vazia_e.any():
        j = pd.concat([j, esquerda[vazia_e]], ignore_index=True)
    if how in ("right", "outer") and vazia_d.any():
        j = pd.concat([j, direita[vazia_d]], ignore_index=True)
    if vazia_e.any():
        print(f"{num(int(vazia_e.sum()))} linha(s) da esquerda com chave vazia: não casam com nada.")
    rel = {"linhas_esquerda": len(esquerda), "linhas_direita": len(direita), "linhas_depois": len(j),
           "chaves_repetidas_na_direita": len(rep), "sem_par": sem_par}
    print(f"Junção por {', '.join(chaves)} ({how}): {num(len(esquerda))} linhas antes, {num(len(j))} depois.")
    if len(rep):
        print(f"Atenção: {num(len(rep))} chave(s) repetida(s) na tabela da direita. Isso duplica linhas e infla"
              " somas. Tire as repetidas ou agregue a direita antes de juntar.")
        if exemplos:
            ex = rep.head(exemplos).map(_mascara) if mascarar else rep.head(exemplos)
            print("  Exemplos:", ex.to_dict("records"))
    if how in ("left", "inner") and len(j) > len(esquerda):
        print(f"Atenção: a junção criou {num(len(j) - len(esquerda))} linha(s) a mais que a tabela da esquerda.")
    if sem_par:
        print(f"{num(sem_par)} linha(s) da esquerda sem par ({pct(sem_par / max(len(esquerda), 1))})."
              + (" Com how='inner', elas saíram da base." if how == "inner" else " Ficaram com vazio."))
        if exemplos:
            ex = diag.loc[diag["_merge"] == "left_only", chaves].drop_duplicates().head(exemplos)
            if mascarar:
                ex = ex.map(_mascara)
            print("  Exemplos sem par:", ex.to_dict("records"))
    return j, rel


def nulos(df: pd.DataFrame, limite_rotulo: float = 1 / 3) -> pd.DataFrame:
    """Quanto falta em cada coluna e o que fazer, pela regra da skill.

    Soma e média ignoram o vazio sem avisar: confira com value_counts(dropna=False).
    - até 5% vazio: tire as linhas só na conta que usa essa coluna;
    - de 5% até um terço: mantenha e mostre à parte ("sem informação");
    - acima de um terço: rotule "Não identificado" (rotular_nulos) e diga no relatório.
    Nunca preencha fluxo (venda, prêmio) com média ou com o mês anterior. Preencher para a frente (ffill)
    só vale para nível que continua valendo (saldo, preço vigente, status).
    """
    if len(df) == 0:
        print("Tabela vazia: nada a conferir.")
        return pd.DataFrame(columns=["vazios", "% vazios", "o que fazer"])
    linhas = []
    for c in df.columns:
        f = float(df[c].isna().mean())
        if f == 0:
            continue
        if pd.api.types.is_numeric_dtype(df[c]):      # número: nunca vira rótulo
            acao = ("tirar só na conta que usa a coluna" if f <= 0.05 else
                    "calcular só com os preenchidos e dizer o n" if f <= limite_rotulo else
                    "não usar como base principal; dizer quantos faltam")
        else:
            acao = ("tirar só na conta que usa a coluna" if f <= 0.05 else
                    "manter e mostrar à parte" if f <= limite_rotulo else
                    'rotular "Não identificado" e avisar no relatório')
        linhas.append({"coluna": c, "vazios": int(df[c].isna().sum()), "% vazios": f, "o que fazer": acao})
    if not linhas:
        print("Nenhuma coluna com vazio.")
        return pd.DataFrame(columns=["vazios", "% vazios", "o que fazer"])
    t = pd.DataFrame(linhas).sort_values("% vazios", ascending=False).set_index("coluna")
    print(t.assign(**{"% vazios": t["% vazios"].map(pct)}).to_string())
    return t


def rotular_nulos(df: pd.DataFrame, colunas, rotulo: str = "Não identificado") -> pd.DataFrame:
    """Troca o vazio de colunas de texto por um rótulo visível, para o grupo não sumir das contas.
    Coluna de número fica como está (rótulo nela quebraria as somas)."""
    d = df.copy()
    for c in ([colunas] if isinstance(colunas, str) else colunas):
        if pd.api.types.is_numeric_dtype(d[c]):
            print(f"'{c}' é número: não rotulei. Calcule só com os preenchidos e diga o n.")
            continue
        d[c] = d[c].astype("object").where(d[c].notna(), rotulo)
    return d


def descritiva(s, nome: Optional[str] = None) -> pd.Series:
    """A tabela descritiva do relatório: n, média, mediana, desvio, CV, assimetria, curtose, mínimo, quartis e máximo.
    CV (desvio / média) só vale com zero real (dinheiro, quantidade). Assimetria acima de 1: use a mediana."""
    s = pd.Series(s).dropna().astype(float)
    media = s.mean()
    return pd.Series({
        "n": len(s), "média": media, "mediana": s.median(), "desvio": s.std(),
        "CV": (s.std() / media) if media else np.nan, "assimetria": s.skew(), "curtose": s.kurt(),
        "mínimo": s.min(), "1º quartil": s.quantile(0.25), "3º quartil": s.quantile(0.75), "máximo": s.max(),
    }, name=nome or s.name)


def ficha_por_grupo(df: pd.DataFrame, grupo: str, valor: str, min_n: int = 30, ordenar: str = "soma") -> pd.DataFrame:
    """A ficha de cada grupo: n, soma, participação, média, mediana, moda, desvio, CV e assimetria.

    A moda serve para valor que se repete (plano, faixa, parcela); em dinheiro contínuo ela diz pouco.
    Marca os grupos com n abaixo de min_n. "Principal" é por valor (soma), não por quantidade, salvo pedido.
    """
    d = df[[grupo, valor]].copy()
    sem_grupo = int(d[grupo].isna().sum())
    if sem_grupo:
        print(f"Atenção: {num(sem_grupo)} linha(s) sem '{grupo}' entraram como \"Não identificado\".")
        d[grupo] = d[grupo].astype("object").where(d[grupo].notna(), "Não identificado")
    sem_valor = int(d[valor].isna().sum())
    if sem_valor:
        print(f"Atenção: {num(sem_valor)} linha(s) sem '{valor}' ficaram fora das contas.")
    d = d.dropna(subset=[valor])
    if d.empty:
        print("Nada para resumir: a base está vazia.")
        return pd.DataFrame()
    g = d.groupby(grupo)[valor]

    def _moda(x):
        m = x.mode()
        return m.iloc[0] if len(m) else np.nan

    t = g.agg(n="size", soma="sum", media="mean", mediana="median", desvio="std")
    t["moda"] = g.agg(_moda)
    t["cv"] = t["desvio"] / t["media"]
    t["assimetria"] = g.skew()
    t["participação"] = t["soma"] / t["soma"].sum()
    t["base pequena"] = t["n"] < min_n
    t = t.sort_values(ordenar, ascending=False)
    return t[["n", "soma", "participação", "media", "mediana", "moda", "desvio", "cv", "assimetria", "base pequena"]]


def lider_por_periodo(df: pd.DataFrame, periodo: str, grupo: str, valor: str, agregacao: str = "sum") -> pd.DataFrame:
    """Quem liderou cada período (mês, trimestre), com a participação, o segundo colocado e a vantagem.

    agregacao="sum" mede por valor; use "size" para medir por quantidade. Empate fica marcado.
    """
    if df.empty:
        print("Nada para ranquear: a base está vazia.")
        return pd.DataFrame()
    df = df.copy()
    sem_grupo = int(df[grupo].isna().sum())
    if sem_grupo:
        print(f"Atenção: {num(sem_grupo)} linha(s) sem '{grupo}' entraram como \"Não identificado\".")
        df[grupo] = df[grupo].astype("object").where(df[grupo].notna(), "Não identificado")
    t = df.groupby([periodo, grupo])[valor].agg(agregacao).rename("valor").reset_index()
    t["participação"] = t["valor"] / t.groupby(periodo)["valor"].transform("sum")
    t = t.sort_values([periodo, "valor"], ascending=[True, False])
    linhas = []
    for p, d in t.groupby(periodo, sort=True):
        a = d.iloc[0]
        b = d.iloc[1] if len(d) > 1 else None
        linhas.append({periodo: p, "líder": a[grupo], "valor": a["valor"], "participação": a["participação"],
                       "segundo": None if b is None else b[grupo],
                       "vantagem": a["valor"] - (0 if b is None else b["valor"]),
                       "empate": bool(b is not None and b["valor"] == a["valor"])})
    r = pd.DataFrame(linhas).set_index(periodo)
    print("Quem mais liderou:", ", ".join(f"{k} ({v}x)" for k, v in r["líder"].value_counts().head(3).items()))
    return r


def confere_total(calculado: float, fonte: float, rotulo: str = "total", tolerancia: float = 0.005) -> bool:
    """Compara um total calculado com o da fonte (tela do sistema, planilha oficial). Tolerância relativa."""
    dif = calculado - fonte
    rel = abs(dif) / abs(fonte) if fonte else (0.0 if calculado == 0 else float("inf"))
    ok = bool(rel <= tolerancia)
    print(f"{'OK' if ok else 'NÃO BATE'}: {rotulo} calculado {num(calculado, 2)} x fonte {num(fonte, 2)}"
          f" (diferença {num(dif, 2)}; {pct(rel, 2)}).")
    return ok


CONFERENCIA_6 = (
    ("funil", "Linhas depois de cada filtro conferidas (funil_filtros), sem sumiço sem explicação"),
    ("metricas", "A regra de cada métrica está escrita: qual valor, qual data, o que fica de fora"),
    ("bate", "O que deveria bater, bate: total com a fonte e soma das partes igual ao todo"),
    ("faltantes", "Os vazios foram tratados pela regra (nulos) e ditos no relatório"),
    ("plausivel", "Os números são plausíveis: ordem de grandeza, sinal, mês incompleto, extremos"),
    ("reroda", "O script roda de cima a baixo de novo e dá o mesmo resultado"),
)


def conferencia(**itens) -> list:
    """A conferência em 6 itens, antes de entregar. Para cada chave (funil, metricas, bate, faltantes,
    plausivel, reroda) passe True (passou), False (não passou) ou um texto com o problema.
    Imprime a lista e devolve o que não passou: isso vai para "Cuidados ao ler" ou é corrigido antes."""
    pendentes = []
    for chave, texto in CONFERENCIA_6:
        v = itens.get(chave)
        if v is None:
            marca = "?? não conferido"
            pendentes.append(texto)
        elif isinstance(v, str):
            marca = f"FALHOU: {v}"
            pendentes.append(f"{texto} ({v})")
        elif bool(v):                          # aceita True e numpy.bool_
            marca = "ok"
        else:
            marca = "FALHOU"
            pendentes.append(texto)
        print(f"[{marca}] {texto}")
    print("Tudo conferido." if not pendentes else f"{len(pendentes)} item(ns) pendente(s): corrija ou declare nos cuidados.")
    return pendentes


# ----------------------------------------------------------------------------
# Estatística: pós-hoc e valores fora do padrão
# ----------------------------------------------------------------------------

def pos_hoc(df: pd.DataFrame, valor: str, grupo: str, parametrico: Optional[bool] = None) -> pd.DataFrame:
    """Depois que comparar_grupos() deu diferença entre 3 ou mais grupos: qual par difere?

    Normal (ou n >= 30 em cada grupo): Games-Howell, que não exige variâncias iguais.
    Senão: Mann-Whitney par a par, com correção de Holm (controla o erro de muitas comparações).
    Rode só se o teste geral deu p < 0,05. Devolve uma linha por par, com a diferença na unidade do dado.
    """
    import pingouin as pg
    d = df[[valor, grupo]].dropna()
    if d[grupo].nunique() < 3:
        print("Com 2 grupos não há pós-hoc: o próprio comparar_grupos já diz se diferem.")
    if parametrico is None:
        parametrico = all(len(v) >= 30 or (len(v) >= 3 and pg.normality(v)["pval"].iloc[0] > 0.05)
                          for _, v in d.groupby(grupo)[valor])
    if parametrico:
        t = pg.pairwise_gameshowell(data=d, dv=valor, between=grupo)
        out = pd.DataFrame({"grupo A": t["A"], "grupo B": t["B"], "diferença": t["diff"],
                            "medida": "média", "p ajustado": t["pval"]})
        metodo = "Games-Howell"
    else:
        t = pg.pairwise_tests(data=d, dv=valor, between=grupo, parametric=False, padjust="holm")
        med = d.groupby(grupo)[valor].median()
        out = pd.DataFrame({"grupo A": t["A"], "grupo B": t["B"],
                            "diferença": [med[a] - med[b] for a, b in zip(t["A"], t["B"])],
                            "medida": "mediana", "p ajustado": t["p-corr"] if "p-corr" in t.columns else t["p-unc"]})
        metodo = "Mann-Whitney par a par com Holm"
    out["difere?"] = np.where(out["p ajustado"] < 0.05, "sim", "não dá para afirmar")
    print(f"Pós-hoc: {metodo}")
    print(out.to_string(index=False))
    out.attrs["metodo"] = metodo
    return out


def fora_do_padrao(s, metodo: str = "auto", limite: float = 2.5) -> pd.DataFrame:
    """Marca os valores fora do padrão (o mês muito acima ou muito abaixo) e dá o percentil real de cada um.

    - "z": escore Z = (valor - média) / desvio; marca |Z| > limite. O padrão é 2,5: com 1,96, cerca de 5% dos
      meses normais sairiam marcados só por acaso. Só vale para série mais ou menos simétrica.
    - "tukey": abaixo de Q1 - 1,5 x IQR ou acima de Q3 + 1,5 x IQR.
    - "auto": série torta (|assimetria| > 1) e toda positiva, como dinheiro, usa Tukey sobre o log (a cauda
      longa não vira "fora do padrão" à toa); torta com zero ou negativo usa Tukey; simétrica usa Z.
    Fora do padrão não é erro: investigue a linha (contrato grande, mês com regra diferente, digitação).
    """
    from scipy.stats import norm
    s = pd.Series(s).dropna().astype(float)
    if len(s) < 4 or s.std() == 0:
        print("Série curta ou constante: não há o que marcar.")
        return pd.DataFrame({"valor": s, "escore z": 0.0, "percentil": s.rank(pct=True), "fora do padrão": False})
    assim = float(s.skew())
    if metodo == "auto":
        metodo = ("tukey-log" if abs(assim) > 1 and (s > 0).all() else "tukey" if abs(assim) > 1 else "z")
    z = (s - s.mean()) / s.std()
    if metodo == "z":
        fora = z.abs() > limite
        acaso = 2 * (1 - norm.cdf(limite)) * len(s)
        nome = f"escore Z acima de {num(limite, 2)}; por acaso, sairiam cerca de {num(acaso, 1)}"
    else:
        base = np.log(s) if metodo == "tukey-log" else s
        q1, q3 = base.quantile(0.25), base.quantile(0.75)
        iqr = q3 - q1
        fora = (base < q1 - 1.5 * iqr) | (base > q3 + 1.5 * iqr)
        nome = "Tukey sobre o log" if metodo == "tukey-log" else "Tukey"
    t = pd.DataFrame({"valor": s, "escore z": z, "percentil": s.rank(pct=True), "fora do padrão": fora})
    t.attrs["metodo"] = nome                    # use no texto do relatório; não escreva o método à mão
    print(f"Método: {nome} (assimetria {assim:.2f}). {int(fora.sum())} de {len(s)} fora do padrão.")
    return t


# ----------------------------------------------------------------------------
# Saída em Excel formatado
# ----------------------------------------------------------------------------

def salvar_excel(abas: dict, caminho: str, formatos: Optional[dict] = None, sobrescrever: bool = False) -> str:
    """Grava uma ou mais tabelas num Excel formatado, pronto para mandar.

    abas: {"Resumo": df1, "Por assessor": df2}. formatos: {coluna: 'reais'|'pct'|'num'|'int'|'data'},
    para todas as abas (pct recebe fração: 0,15 = 15%). Colunas de data são formatadas sozinhas.
    Sai com cabeçalho destacado, largura no tamanho do texto, primeira linha congelada e filtro.
    Regras: arquivo novo, com a data no nome; nunca grava por cima de planilha que tem fórmula;
    dado com cliente fica só na pasta local (~/Documents/Análises VMB/), nunca no Drive compartilhado.
    """
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    if os.path.exists(caminho):
        if not sobrescrever:
            raise FileExistsError(f"{caminho} já existe. Use outro nome (com a data) ou sobrescrever=True.")
        wb0 = load_workbook(caminho)
        if any(isinstance(c.value, str) and c.value.startswith("=")
               for ws in wb0.worksheets for linha in ws.iter_rows() for c in linha):
            raise PermissionError("Esse arquivo tem fórmulas. Não gravo por cima: salve com outro nome.")
    codigos = {"reais": 'R$ #,##0.00', "pct": '0.0%', "num": '#,##0.00', "int": '#,##0', "data": 'DD/MM/YYYY'}
    formatos = formatos or {}
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    with pd.ExcelWriter(caminho, engine="openpyxl") as w:
        for nome, df in abas.items():
            d = df.copy()
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = [" ".join(str(x) for x in c if str(x) != "").strip() for c in d.columns]
            indice_util = (isinstance(d.index, pd.MultiIndex) or d.index.name is not None
                           or not pd.api.types.is_integer_dtype(d.index))
            d = d.reset_index() if indice_util else d.reset_index(drop=True)
            for c in d.columns:
                if pd.api.types.is_datetime64_any_dtype(d[c]) and getattr(d[c].dt, "tz", None) is not None:
                    d[c] = d[c].dt.tz_localize(None)
            d.columns = [str(c) for c in d.columns]
            folha = re.sub(r"[\[\]:*?/\\]", "-", str(nome))[:31] or "Planilha"
            d.to_excel(w, sheet_name=folha, index=False)
            ws = w.sheets[folha]
            cab = PatternFill("solid", fgColor="E6F6FA")
            for cel in ws[1]:
                cel.font = Font(bold=True, color="16232F")
                cel.fill = cab
                cel.alignment = Alignment(vertical="center")
            for j, c in enumerate(d.columns, start=1):
                letra = get_column_letter(j)
                f = formatos.get(c) or ("data" if pd.api.types.is_datetime64_any_dtype(d[c]) else None)
                if f:
                    for (cel,) in ws.iter_rows(min_row=2, min_col=j, max_col=j):
                        cel.number_format = codigos[f]
                maior = max([len(str(c))] + [len(str(v)) for v in d[c].head(200).tolist()])
                ws.column_dimensions[letra].width = min(max(10, maior + 2), 50)
            ws.freeze_panes = "A2"
            if ws.max_row > 1:
                ws.auto_filter.ref = ws.dimensions
    print("Excel gravado em", caminho)
    return caminho


# ----------------------------------------------------------------------------
# Gráficos (moldura VMB: as cores do painel padrão, as mesmas da skill painel-padrao-vmb)
# ----------------------------------------------------------------------------

# Cores dos dois modos. A paleta de gráfico é a validada em 08/11/2026 (daltonismo e contraste) sobre o cartão
# de cada modo: #FFFFFF no claro e #16212A no escuro. Sempre nesta ordem; a cor segue a coisa.
TEMAS = {
    "claro": {
        "cartao": "#FFFFFF", "tinta": "#16232F", "texto-2": "#33424E", "apagado": "#5F6E7A", "grade": "#EEF2F5",
        "neutro": "#BAC4CC", "acento": "#12B6D3",
        "serie-1": "#0A8CA3", "serie-2": "#E0604C", "serie-3": "#34489A", "serie-4": "#C2841A",
        "faixa-alfa": 0.16, "area-alfa": 0.12, "meio-divergente": "#F1F4F6",
    },
    "escuro": {
        "cartao": "#16212A", "tinta": "#FFFFFF", "texto-2": "#C9D4DA", "apagado": "#9FB0BA", "grade": "#242E37",
        "neutro": "#4A5966", "acento": "#12B6D3",
        "serie-1": "#0E9AB4", "serie-2": "#DD6450", "serie-3": "#5A62CC", "serie-4": "#BF8420",
        "faixa-alfa": 0.24, "area-alfa": 0.18, "meio-divergente": "#2A3640",
    },
}
TEMA = "claro"
PALETA = [TEMAS["claro"][f"serie-{i}"] for i in range(1, 5)]
COR_PRIMARIA, COR_DESTAQUE, COR_SECUNDARIA = PALETA[0], PALETA[1], TEMAS["claro"]["neutro"]
LETRA_GRAFICO = ["Helvetica Neue", "Arial", "DejaVu Sans"]   # o Inter do painel não está instalado no Mac; Helvetica Neue é a mais próxima


def cor(nome: str) -> str:
    """Cor do modo ativo: 'serie-1'...'serie-4', 'tinta', 'texto-2', 'apagado', 'grade', 'neutro', 'cartao'.
    Use nos gráficos feitos à mão, para eles também saírem nos dois modos."""
    return TEMAS[TEMA][nome]


def estilo(tema: Optional[str] = None, paleta: Optional[list] = None):
    """Aplica o estilo dos gráficos no padrão VMB. tema='claro' ou 'escuro' (sem tema, mantém o atual).
    Fundo na cor do cartão, sem moldura nem traços, grade fina, paleta validada. Devolve o pyplot."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    global TEMA, PALETA, COR_PRIMARIA, COR_DESTAQUE, COR_SECUNDARIA
    if isinstance(tema, (list, tuple)):        # compatível com o antigo estilo([cores])
        tema, paleta = None, list(tema)
    if tema:
        if tema not in TEMAS:
            raise ValueError("tema deve ser 'claro' ou 'escuro'")
        TEMA = tema
    t = TEMAS[TEMA]
    PALETA = list(paleta) if paleta else [t[f"serie-{i}"] for i in range(1, 5)]
    COR_PRIMARIA, COR_DESTAQUE, COR_SECUNDARIA = PALETA[0], PALETA[1 % len(PALETA)], t["neutro"]
    plt.rcParams.update({
        "figure.figsize": (9.6, 5.0), "figure.dpi": 120, "savefig.dpi": 150, "savefig.bbox": "tight", "savefig.pad_inches": 0.15,
        "figure.facecolor": t["cartao"], "axes.facecolor": t["cartao"], "savefig.facecolor": t["cartao"],
        "font.family": LETRA_GRAFICO, "font.size": 12, "text.color": t["texto-2"],
        "axes.titlesize": 13, "axes.titleweight": "normal", "axes.titlelocation": "left", "axes.titlecolor": t["apagado"],
        "axes.titlepad": 12, "axes.labelcolor": t["apagado"], "axes.labelsize": 12,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.spines.bottom": False,
        "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
        "grid.color": t["grade"], "grid.alpha": 1.0, "grid.linewidth": 1.0,
        "xtick.color": t["apagado"], "ytick.color": t["apagado"], "xtick.labelsize": 11.5, "ytick.labelsize": 11.5,
        "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 7, "ytick.major.pad": 7,
        "axes.prop_cycle": plt.cycler(color=PALETA),
        "legend.frameon": False, "legend.fontsize": 11.5, "legend.labelcolor": t["texto-2"],
        "lines.solid_capstyle": "round", "lines.dash_capstyle": "round",
    })
    return plt


def dois_temas(desenhar, arquivo: str) -> str:
    """Desenha o mesmo gráfico nos dois modos: `arquivo` (claro) e `arquivo-escuro` (escuro).
    `desenhar(caminho)` desenha e grava. Exemplo:
        dois_temas(lambda f: grafico_serie(s, "", f), o("01_serie.png"))
    achado() acha a versão escura sozinho e o relatório troca junto com o botão Claro / Escuro."""
    import matplotlib.pyplot as plt
    raiz, ext = os.path.splitext(arquivo)
    antes = TEMA
    for tema, destino in (("claro", arquivo), ("escuro", f"{raiz}-escuro{ext}")):
        estilo(tema)
        desenhar(destino)
        plt.close("all")
    estilo(antes)
    return arquivo


def _fmt_eixo(ax, formato: str = "reais", eixo: str = "y"):
    from matplotlib.ticker import FuncFormatter
    f = {"reais": lambda v, _: reais_curto(v), "pct": lambda v, _: pct(v, 0),
         "num": lambda v, _: num(v)}[formato]
    (ax.yaxis if eixo == "y" else ax.xaxis).set_major_formatter(FuncFormatter(f))


def _eixo_meses(ax, n_meses: int):
    """Datas do eixo x como 'jan/25', com espaçamento que não embola."""
    import matplotlib.dates as mdates
    from matplotlib.ticker import FuncFormatter
    passo = 1 if n_meses <= 12 else 3 if n_meses <= 36 else 6 if n_meses <= 72 else 12
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=passo))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: mes_curto(mdates.num2date(v).replace(tzinfo=None))))


def _ponto_final(ax, x, y, cor_ponto: str):
    """Ponto final com aro na cor do cartão (como no painel)."""
    ax.scatter([x], [y], s=70, color=cor_ponto, edgecolor=cor("cartao"), linewidth=2.2, zorder=5)


def grafico_serie(s: pd.Series, titulo: str = "", arquivo: Optional[str] = None, formato: str = "reais",
                  media_movel: Optional[int] = 3, anotar_ultimo: bool = True, eventos: Optional[dict] = None):
    """Linha mensal reta, com área de um tom só e ponto final. Com média móvel, o mês a mês fica em cinza.
    eventos: {"2026-05-01": "regra nova da seguradora", ...} vira uma linha pontilhada com o texto no topo,
    para quem lê ligar a mudança da curva ao que aconteceu.
    No relatório, deixe o título vazio: o título do cartão diz a conclusão e a nota diz o que o gráfico mostra."""
    plt = estilo()
    fig, ax = plt.subplots()
    c1 = cor("serie-1")
    if media_movel:
        ax.plot(s.index, s.values, color=cor("neutro"), lw=1.5, label="mês a mês")
        mm = s.rolling(media_movel).mean()
        ax.plot(mm.index, mm.values, color=c1, lw=2.6, label=f"média de {media_movel} meses")
        ax.legend(loc="upper left")
        fim = mm.dropna()
    else:
        ax.plot(s.index, s.values, color=c1, lw=2.6)
        ax.fill_between(s.index, s.values, 0, color=c1, alpha=TEMAS[TEMA]["area-alfa"], lw=0)
        fim = s.dropna()
    if len(fim):
        _ponto_final(ax, fim.index[-1], fim.iloc[-1], c1)
    if anotar_ultimo and len(s):
        f = {"reais": reais_curto, "pct": pct, "num": num}[formato]
        ax.annotate(f(s.iloc[-1]), (s.index[-1], s.iloc[-1]), xytext=(10, 0), textcoords="offset points",
                    va="center", fontsize=12, fontweight="bold", color=cor("tinta"))
    dentro = [(pd.Timestamp(q), txt) for q, txt in (eventos or {}).items()
              if len(s) and s.index.min() <= pd.Timestamp(q) <= s.index.max()]
    if eventos and len(dentro) < len(eventos):
        print(f"Aviso: {len(eventos) - len(dentro)} evento(s) fora do período do gráfico ficaram de fora.")
    for k, (x, texto) in enumerate(sorted(dentro)):
        ax.axvline(x, color=cor("apagado"), lw=1, ls=(0, (2, 3)), zorder=1)
        ax.annotate(texto, (x, 1), xycoords=("data", "axes fraction"), xytext=(4, -2 - 14 * (k % 2)),
                    textcoords="offset points", va="top", ha="left", fontsize=10, color=cor("apagado"))
    _fmt_eixo(ax, formato)
    _eixo_meses(ax, len(s))
    ax.set_ylim(bottom=0)
    if titulo:
        ax.set_title(titulo)
    ax.set_xlabel("")
    if arquivo:
        fig.savefig(arquivo)
    return fig, ax


def grafico_projecao(s: pd.Series, resultado: dict, titulo: str = "", arquivo: Optional[str] = None,
                     formato: str = "reais", meses_historico: int = 36):
    """Realizado (linha cheia) + projeção (tracejada, mesma cor: é a mesma métrica) + faixa provável sombreada."""
    plt = estilo()
    p = resultado["projecao"]
    h = s.dropna().iloc[-meses_historico:]
    c1 = cor("serie-1")
    fig, ax = plt.subplots()
    ax.plot(h.index, h.values, color=c1, lw=2.6, label="realizado")
    ponte = pd.concat([h.iloc[-1:], p["previsto"]])
    modelo = resultado["modelo"]
    if not modelo.startswith("Holt"):          # Holt é nome próprio: fica com maiúscula
        modelo = modelo[0].lower() + modelo[1:]
    ax.fill_between(p.index, p["inf"], p["sup"], color=c1, alpha=TEMAS[TEMA]["faixa-alfa"], lw=0, label="faixa provável")
    ax.plot(ponte.index, ponte.values, color=c1, lw=2.2, ls=(0, (4, 3)), label=f"projeção: {modelo}")
    _ponto_final(ax, h.index[-1], h.iloc[-1], c1)
    _fmt_eixo(ax, formato)
    _eixo_meses(ax, len(h) + len(p))
    if titulo:
        ax.set_title(titulo)
    ax.legend(loc="upper left")
    ax.set_ylim(bottom=0)
    if arquivo:
        fig.savefig(arquivo)
    return fig, ax


def grafico_barras(s: pd.Series, titulo: str = "", arquivo: Optional[str] = None, formato: str = "reais",
                   destaque: Optional[str] = None, horizontal: bool = True, n_rotulo: Optional[pd.Series] = None,
                   n: Optional[pd.Series] = None, min_n: int = 0):
    """Barras ordenadas por valor, com rótulo na ponta. n_rotulo mostra o n de cada barra.
    - Só valores positivos: barras na cor 1; com `destaque`, as outras ficam cinza e o destaque fica na cor 1.
    - Com valores negativos (variação): acima de zero na cor 1, abaixo em coral (o divergente do painel padrão);
      o destaque ganha o nome em negrito.
    - Com `n` (casos por item) e `min_n` (ex.: 30), os itens com base pequena saem do gráfico e uma nota
      no rodapé diz quais saíram. Use em ranking de taxa ou de média."""
    plt = estilo()
    fora = []
    if n is not None and min_n:
        n_de = lambda i: 0 if pd.isna(n.get(i, 0)) else n.get(i, 0)  # noqa: E731
        fora = [str(i) for i in s.index if n_de(i) < min_n]
        s = s[[n_de(i) >= min_n for i in s.index]]
        if s.empty:
            raise ValueError(f"Nenhum item tem base suficiente (n >= {min_n}): não há ranking a mostrar.")
        if n_rotulo is None:
            n_rotulo = n
    s = s.sort_values(ascending=horizontal)
    tem_neg = bool((s < 0).any())
    eh_dest = [destaque is not None and str(i) == str(destaque) for i in s.index]
    if tem_neg:
        cores = [cor("serie-1") if v >= 0 else cor("serie-2") for v in s.values]
    elif destaque is not None:
        cores = [cor("serie-1") if d else cor("neutro") for d in eh_dest]
    else:
        cores = [cor("serie-1")] * len(s)
    fig, ax = plt.subplots(figsize=(9.6, max(3.6, 0.42 * len(s) + 1.3)) if horizontal else None)
    f = {"reais": reais_curto, "pct": pct, "num": num}[formato]
    if horizontal:
        from matplotlib.ticker import MaxNLocator
        ax.barh([str(i) for i in s.index], s.values, color=cores, height=0.62)
        for y, v, i in zip(range(len(s)), s.values, s.index):
            extra = f"  (n={num(n_rotulo[i])})" if n_rotulo is not None else ""
            # valor negativo: rótulo à esquerda da ponta da barra, para não ficar em cima dela
            ax.text(v, y, f" {f(v)}{extra} " if v >= 0 else f"{f(v)}{extra} ", va="center",
                    ha="left" if v >= 0 else "right", fontsize=11, color=cor("texto-2"))
        amplitude = max(s.max(), 0) - min(s.min(), 0)
        if tem_neg:
            ax.axvline(0, color=cor("apagado"), lw=1)
            ax.set_xlim(s.min() - amplitude * 0.24, max(s.max(), 0) + amplitude * 0.17)
        else:
            ax.set_xlim(0, s.max() + amplitude * 0.18)
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        _fmt_eixo(ax, formato, "x")
        for rot, d in zip(ax.get_yticklabels(), eh_dest):
            rot.set_color(cor("tinta") if d else cor("texto-2"))
            if d:
                rot.set_fontweight("bold")
    else:
        ax.bar([str(i) for i in s.index], s.values, color=cores, width=0.62)
        ax.grid(axis="x", visible=False)
        _fmt_eixo(ax, formato)
    if fora:
        nota = (f"Fora do gráfico por base pequena (n < {min_n}): " + ", ".join(fora[:6])
                + (f" e mais {len(fora) - 6}" if len(fora) > 6 else ""))
        fig.text(0.01, -0.01, nota, ha="left", va="top", fontsize=10, color=cor("apagado"))
        print(nota)
    if titulo:
        ax.set_title(titulo)
    if arquivo:
        fig.savefig(arquivo)
    return fig, ax


def grafico_dispersao(df: pd.DataFrame, x: str, y: str, titulo: str = "", arquivo: Optional[str] = None,
                      formato_x: str = "num", formato_y: str = "num", reta: bool = True):
    """Dispersão com reta de tendência e o r de Spearman no canto."""
    plt = estilo()
    d = df[[x, y]].dropna()
    fig, ax = plt.subplots()
    ax.scatter(d[x], d[y], color=cor("serie-1"), alpha=0.55, s=28, edgecolor="none")
    if reta and len(d) > 2:
        a, b = np.polyfit(d[x], d[y], 1)
        xs = np.linspace(d[x].min(), d[x].max(), 50)
        ax.plot(xs, a * xs + b, color=cor("serie-2"), lw=2.2)
    r = d[x].corr(d[y], method="spearman")
    ax.text(0.99, 0.02, f"r = {r:.2f} ({forca(r)}), n = {len(d)}", transform=ax.transAxes, ha="right",
            fontsize=11, color=cor("apagado"))
    ax.grid(axis="x", visible=True)
    _fmt_eixo(ax, formato_x, "x")
    _fmt_eixo(ax, formato_y, "y")
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    if titulo:
        ax.set_title(titulo)
    if arquivo:
        fig.savefig(arquivo)
    return fig, ax


def grafico_heatmap_correlacao(df: pd.DataFrame, colunas: Optional[list] = None, titulo: str = "",
                               arquivo: Optional[str] = None, metodo: str = "spearman"):
    """Mapa de calor da correlação, no divergente do painel padrão: coral (negativa) ← cinza → ciano (positiva)."""
    plt = estilo()
    import seaborn as sns
    from matplotlib.colors import LinearSegmentedColormap
    cols = colunas or list(df.select_dtypes("number").columns)
    m = df[cols].corr(method=metodo)
    mapa = LinearSegmentedColormap.from_list("vmb_divergente", [cor("serie-2"), cor("meio-divergente"), cor("serie-1")])
    fig, ax = plt.subplots(figsize=(1.1 * len(cols) + 3, 0.9 * len(cols) + 2))
    sns.heatmap(m, annot=True, fmt=".2f", cmap=mapa, vmin=-1, vmax=1, center=0, square=True, linewidths=1,
                linecolor=cor("cartao"), cbar_kws={"shrink": 0.7}, ax=ax, mask=np.triu(np.ones_like(m, dtype=bool), k=1))
    if titulo:
        ax.set_title(titulo)
    ax.grid(False)
    if arquivo:
        fig.savefig(arquivo)
    return fig, ax


def grafico_heatmap_mes_ano(s: pd.Series, titulo: str = "", arquivo: Optional[str] = None, formato: str = "reais"):
    """Mapa de calor mês x ano de uma série mensal: mostra de uma vez a sazonalidade (colunas) e o crescimento
    (linhas). Escala sequencial do Kit (ciano). Mês sem dado fica em branco, sem virar zero."""
    plt = estilo()
    import seaborn as sns
    from matplotlib.colors import LinearSegmentedColormap
    d = pd.Series(s.values, index=pd.DatetimeIndex(s.index)).dropna()
    if d.empty:
        raise ValueError("Série vazia: não há mapa de calor a desenhar.")
    tab = (pd.DataFrame({"v": d.values, "ano": d.index.year, "mes": d.index.month})
           .pivot_table(index="ano", columns="mes", values="v", aggfunc="sum").reindex(columns=range(1, 13)))
    seq = (["#5CC4D9", "#1FA9C4", "#0A8CA3", "#0B6474"] if TEMA == "claro"
           else ["#0B7C91", "#1FA9C4", "#5CC4D9", "#A8E3EE"])
    mapa = LinearSegmentedColormap.from_list("vmb_sequencial", seq)
    f = {"reais": reais_curto, "pct": pct, "num": num}[formato]
    rot = tab.map(lambda v: "" if pd.isna(v) else f(v).replace("R$ ", ""))
    fig, ax = plt.subplots(figsize=(12, 0.62 * len(tab) + 1.6))
    sns.heatmap(tab, annot=rot.values, fmt="", cmap=mapa, linewidths=2, linecolor=cor("cartao"), cbar=False,
                ax=ax, annot_kws={"fontsize": 10.5})
    ax.set_xticklabels(MESES, rotation=0)
    ax.set_yticklabels([str(a) for a in tab.index], rotation=0)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.grid(False)
    if titulo:
        ax.set_title(titulo)
    if arquivo:
        fig.savefig(arquivo)
    return fig, ax


def img_base64(caminho: str) -> str:
    """PNG -> 'data:image/png;base64,...' para embutir o gráfico no relatório HTML (arquivo único)."""
    import base64
    return "data:image/png;base64," + base64.b64encode(open(caminho, "rb").read()).decode()


def tabela_html(df: pd.DataFrame, formatos: Optional[dict] = None, indice: bool = True) -> str:
    """DataFrame -> <table> HTML com números formatados (formatos: {coluna: 'reais'|'pct'|'num'|'reais_curto'})."""
    fm = {"reais": reais, "pct": pct, "num": num, "reais_curto": reais_curto}
    d = df.copy()
    if indice:  # índice vira coluna: um cabeçalho só, sem a linha extra do nome do índice
        sem_nome = d.index.name is None and not isinstance(d.index, pd.MultiIndex)
        d = d.reset_index()
        if sem_nome:                            # sem nome, o pandas chamaria a coluna de "index"
            d = d.rename(columns={"index": ""})
        indice = False
    d.columns = [str(c) for c in d.columns]
    for c, f in (formatos or {}).items():
        if c in d.columns:
            d[c] = d[c].map(fm[f])
    return d.to_html(index=indice, border=0, classes="tabela", na_rep="-", escape=True)


# ----------------------------------------------------------------------------
# Relatório HTML (arquivo único, na moldura VMB, o visual do painel padrão)
# ----------------------------------------------------------------------------

def _esc(t: str) -> str:
    import html
    return html.escape(str(t))


# Ícones de traço do painel (24 x 24, traço 1,7). Nunca cheios nem coloridos.
ICONES = {
    "tendencia": '<path d="M4 19h16"/><path d="M6 15l4-4 3 3 5-6"/><path d="M15 8h3v3"/>',
    "documento": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h4"/>',
    "funil": '<path d="M4 5h16l-6 7v6l-4 2v-8z"/>',
    "dinheiro": '<rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M7 9.5v5M17 9.5v5"/>',
    "alvo": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.5"/>',
    "pessoas": '<circle cx="9" cy="8" r="3"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0"/><path d="M16 5.5a3 3 0 0 1 0 5.5M17.5 19a5.5 5.5 0 0 0-2.5-4.6"/>',
    "calendario": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>',
    "escudo": '<path d="M12 3l7 3v5c0 4.5-3 8.5-7 10-4-1.5-7-5.5-7-10V6z"/>',
}


def _icone(nome: str) -> str:
    return ('<span class="icone" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONES.get(nome, ICONES["tendencia"])}</svg></span>')


def _icone_pelo_rotulo(rotulo: str) -> str:
    r = rotulo.lower()
    regras = [("dinheiro", ("médio", "medio", "ticket", "mediana")), ("alvo", ("fechamento", "meta", "projeç", "provável")),
              ("funil", ("conversão", "conversao", "taxa", "fecham")), ("pessoas", ("assessor", "cliente", "especialista")),
              ("documento", ("apólice", "apolice", "proposta", "contrato")), ("calendario", ("mês", "dias", "prazo"))]
    for nome, chaves in regras:
        if any(k in r for k in chaves):
            return nome
    return "tendencia"


def _variacao_html(variacao=None, comparacao: str = "", inverter: bool = False, casas: int = 0) -> str:
    """▲ verde / ▼ vermelho + a comparação. variacao: fração (0.15 = +15%) ou texto ('+3,2 p.p.').
    inverter=True quando cair é bom (cancelamento, prazo)."""
    if variacao is None:
        return _esc(comparacao)
    if isinstance(variacao, str):
        txt = variacao.strip()
        neg = txt.startswith(("-", "−", "▼"))
        txt = txt.lstrip("+-−▲▼ ")
    else:
        neg = variacao < 0
        txt = pct(abs(variacao), casas)
    classe = "ruim" if neg != inverter else "bom"
    return f'<b class="{classe}">{"▼" if neg else "▲"} {_esc(txt)}</b>' + (f" {_esc(comparacao)}" if comparacao else "")


def cartao(numero: str, rotulo: str, comparacao: str = "", variacao=None, icone: Optional[str] = None,
           inverter: bool = False) -> str:
    """Indicador do painel: ícone, rótulo, número e a comparação.
    variacao (opcional): fração ou texto; vira ▲/▼ colorido antes da comparação ('vs. 245 em jan–out/25').
    icone: tendencia, documento, funil, dinheiro, alvo, pessoas, calendario, escudo (sem ele, sai pelo rótulo)."""
    linha = _variacao_html(variacao, comparacao, inverter)
    var = f'<span class="variacao">{linha}</span>' if linha else ""
    return (f'<article class="cartao indicador"><div class="ind-cab">{_icone(icone or _icone_pelo_rotulo(rotulo))}'
            f'<span class="rotulo">{_esc(rotulo)}</span></div><span class="valor num" data-conta>{_esc(numero)}</span>{var}</article>')


def cartao_destaque(numero: str, rotulo: str, variacao=None, comparacao: str = "", mini: Optional[list] = None,
                    barra: Optional[dict] = None, icone: str = "tendencia", inverter: bool = False) -> str:
    """O número herói (cartão de destaque do painel), no topo do relatório.
    mini: até 2 itens (rótulo, valor) ou (rótulo, valor, detalhe), embaixo do número.
    barra: dict(atual=, referencia=, titulo=, rotulo_atual=, rotulo_referencia=), a barra do atual com uma marca na
    referência (ano anterior ou meta). A legenda usa reais_curto; passe formato=num ou pct para outra unidade."""
    partes = [f'<article class="cartao destaque c6"><div class="cartao-topo"><span class="rotulo">{_esc(rotulo)}</span>{_icone(icone)}</div>',
              f'<span class="valor num" data-conta>{_esc(numero)}</span>']
    linha = _variacao_html(variacao, comparacao, inverter)
    if linha:
        partes.append(f'<span class="variacao">{linha}</span>')
    if mini:
        itens = []
        for m in mini[:2]:
            det = f"<span>{_esc(m[2])}</span>" if len(m) > 2 and m[2] else ""
            itens.append(f"<div><small>{_esc(m[0])}</small><strong>{_esc(m[1])}</strong>{det}</div>")
        partes.append(f'<div class="mini num">{"".join(itens)}</div>')
    if barra:
        fmt = barra.get("formato", reais_curto)
        at, ref = float(barra["atual"]), float(barra["referencia"])
        maior = max(at, ref) or 1.0
        rot_at = f'{_esc(barra.get("rotulo_atual", "Atual"))}: <b>{_esc(fmt(at))}</b>'
        rot_ref = f'<i class="marca-mini"></i>{_esc(barra.get("rotulo_referencia", "Referência"))}: <b>{_esc(fmt(ref))}</b>'
        esq, dir_ = (rot_at, rot_ref) if ref >= at else (rot_ref, rot_at)   # cada rótulo do lado em que está na barra
        partes.append(
            f'<div class="comparativo"><p class="comp-titulo">{_esc(barra.get("titulo", ""))}</p>'
            f'<div class="comp-trilho"><div class="comp-barra" data-w="{at / maior:.4f}"></div>'
            f'<span class="comp-marca" data-x="{ref / maior:.4f}" title="{_esc(barra.get("rotulo_referencia", ""))}"></span></div>'
            f'<div class="comp-legenda num"><span>{esq}</span><span>{dir_}</span></div></div>')
    partes.append("</article>")
    return "".join(partes)


def achado(titulo: str, texto: str, grafico: Optional[str] = None, legenda: str = "",
           tabela: Optional[str] = None) -> str:
    """Cartão de achado. titulo = a conclusão. texto = 2-3 frases (aceita <strong>). legenda = a nota do cartão,
    dizendo o que o gráfico mostra. grafico = caminho do PNG; se existir o `-escuro` ao lado (feito com
    dois_temas), o relatório troca o gráfico junto com o botão Claro / Escuro.
    Com gráfico, o cartão ocupa a linha (texto à esquerda, gráfico à direita); sem gráfico, meia linha."""
    nota = f'<span class="nota">{_esc(legenda)}</span>' if legenda else ""
    corpo = f'<p>{texto}</p>' + (f'<div class="tabela-wrap">{tabela}</div>' if tabela else "")
    if not grafico:
        return f'<article class="cartao achado sem-grafico c6"><h2>{_esc(titulo)}</h2>{nota}<div class="achado-texto">{corpo}</div></article>'
    raiz, ext = os.path.splitext(grafico)
    escuro = f"{raiz}-escuro{ext}"
    if os.path.exists(escuro):
        imgs = (f'<img class="graf claro" src="{img_base64(grafico)}" alt="{_esc(titulo)}">'
                f'<img class="graf escuro" src="{img_base64(escuro)}" alt="{_esc(titulo)}">')
    else:
        imgs = f'<img class="graf unico" src="{img_base64(grafico)}" alt="{_esc(titulo)}">'
    return (f'<article class="cartao achado com-grafico c12"><h2>{_esc(titulo)}</h2>{nota}'
            f'<div class="achado-corpo"><div class="achado-texto">{corpo}</div><figure class="figura">{imgs}</figure></div></article>')


def _ajustar_larguras(blocos: list) -> list:
    """Achados sem gráfico andam em pares (meia linha cada); o que sobrar sozinho ocupa a linha inteira."""
    saida, seq = [], []
    for b in list(blocos) + [None]:
        if b is not None and " sem-grafico c6" in b:
            seq.append(b)
            continue
        if len(seq) % 2:
            seq[-1] = seq[-1].replace(" sem-grafico c6", " sem-grafico c12", 1)
        saida += seq
        seq = []
        if b is not None:
            saida.append(b)
    return saida


def montar_relatorio(destino: str, titulo: str, subtitulo: str, encontramos: str, importa: str,
                     acoes: list, cartoes: list, achados: list, cuidados: list, metodo: str,
                     projecao: Optional[str] = None, rodape: str = "", nome_pagina: Optional[str] = None,
                     destaque: Optional[str] = None, periodo: str = "", data_dados: str = "",
                     area: str = "VMB Invest", implicacoes: Optional[list] = None) -> str:
    """Preenche templates/relatorio.html (moldura VMB, o visual do painel padrão) e grava em destino.

    titulo: a conclusão ou o tema, na barra da moldura. area: a linha pequena acima do título (a área de quem
        pediu, por exemplo "Estratégia e Risco"; sem ela, "VMB Invest").
    periodo e data_dados: as pílulas da barra ("jan/24 a out/26", "08/11/2026"). subtitulo: a fonte, no rodapé.
    destaque: cartao_destaque(...), o número herói; os cartões (cartao(...)) ficam ao lado, em 2 colunas.
        Sem destaque, os cartões ocupam a linha toda.
    achados: lista de achado(...). projecao: um achado(...) que vira a seção Projeção.
    implicacoes: lista de frases "o que isso significa", com as explicações alternativas; vira um cartão
        depois dos achados. acoes: lista simples, ou {"curto": [...], "medio": [...]} para separar o que
        fazer agora do que fazer nos próximos meses (com limiar tirado do dado, ex.: o 3º quartil).
    O resumo (encontramos, importa, acoes) é escrito por último, depois dos achados.
    nome_pagina: nome curto (2 a 4 palavras) da aba e da galeria, se for publicar.
    Os textos aceitam HTML simples (<strong>, <em>). O arquivo já segue as regras das páginas publicadas (Artifact):
    dá para abrir local e publicar o mesmo arquivo. Depois de gravar, confira na tela (scripts/print_relatorio.sh).
    """
    from datetime import date
    hoje = date.today().strftime("%d/%m/%Y")
    pasta = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    h = open(os.path.join(pasta, "templates", "relatorio.html"), encoding="utf-8").read()
    marca = os.path.join(pasta, "templates", "marca")
    if destaque:
        numeros = f'<div class="linha">{destaque}<div class="indicadores c6">{"".join(cartoes)}</div></div>'
    else:
        numeros = f'<div class="indicadores largos">{"".join(cartoes)}</div>' if cartoes else ""
    pilulas = ""
    if periodo:
        pilulas += f'<span class="pilula periodo">{_esc(periodo)}</span>'
    if data_dados:
        pilulas += f'<span class="pilula">Dados de {_esc(data_dados)}</span>'
    blocos = _ajustar_larguras(achados)
    secao_ach = f'<h2 class="secao">Achados</h2><div class="linha">{"".join(blocos)}</div>' if blocos else ""
    secao_proj = f'<h2 class="secao">Projeção</h2><div class="linha">{projecao}</div>' if projecao else ""
    secao_impl = ""
    if implicacoes:
        icone_impl = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
                      'stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h13M12 6l6 6-6 6"/></svg>')
        secao_impl = ('<div class="linha"><article class="cartao c12"><div class="cab">'
                      f'<span class="icone" aria-hidden="true">{icone_impl}</span><h2>O que isso significa</h2></div>'
                      '<ul class="pontos">' + "".join(f"<li><span>{i}</span></li>" for i in implicacoes)
                      + '</ul></article></div>')
    if isinstance(acoes, dict):
        nomes = {"curto": "Agora", "agora": "Agora", "medio": "Nos próximos meses", "médio": "Nos próximos meses",
                 "longo": "Mais adiante", "depois": "Mais adiante"}
        acoes_html = ""
        for chave, lista in acoes.items():
            rotulo = nomes.get(str(chave).strip().lower())
            if rotulo is None:
                rotulo = str(chave)
                print(f"Aviso: prazo '{chave}' fora do padrão (curto, medio, longo); entrou com o próprio nome.")
            if lista:
                acoes_html += (f'<li class="prazo">{_esc(rotulo)}</li>'
                               + "".join(f"<li><span>{a}</span></li>" for a in lista))
    else:
        acoes_html = "".join(f"<li><span>{a}</span></li>" for a in acoes)
    valores = {
        "nome_pagina": _esc(nome_pagina or titulo), "titulo": _esc(titulo), "area": _esc(area),
        "logo_preta": img_base64(os.path.join(marca, "logo-preta.png")),
        "logo_branca": img_base64(os.path.join(marca, "logo-branca.png")),
        "pilulas": pilulas, "numeros": numeros,
        "encontramos": f"<p>{encontramos}</p>", "importa": f"<p>{importa}</p>",
        "acoes": acoes_html,
        "achados": secao_ach, "projecao": secao_proj, "implicacoes": secao_impl,
        "cuidados": "".join(f"<li><span>{c}</span></li>" for c in cuidados), "metodo": metodo,
        "fonte": _esc(subtitulo),
        "rodape": _esc(rodape or f"Análise feita em {hoje} · VMB Invest" + (f" · {area}" if area and area != "VMB Invest" else "")),
    }
    for k, v in valores.items():
        h = h.replace("{{" + k + "}}", v)
    faltou = re.findall(r"\{\{(\w+)\}\}", h)
    if faltou:
        print("Atenção: marcadores não preenchidos:", sorted(set(faltou)))
    os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(h)
    print("Relatório gravado em", destino)
    return destino


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        df = ler(sys.argv[1])
        print()
        print(perfil(df).to_string())
    else:
        print(__doc__)
