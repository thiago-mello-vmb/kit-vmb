"""Os números do exemplo, num lugar só. Família e valores fictícios.

Mude uma premissa aqui e gere de novo: o texto, as tabelas e o apêndice acompanham.
O documento.py lê o dicionário DADOS; no Markdown, cada número entra como {{nome|formato}}.
"""

# Premissas desta conta (as mesmas que aparecem no topo da seção 3 do exemplo.md)
RENDA_MENSAL = 18_000          # renda da família, por mês
DESPESA_MENSAL = 12_000        # despesa da família, por mês
ANOS_PROTECAO = 5              # anos para a família se reorganizar
SALDO_FINANCIAMENTO = 240_000  # saldo do financiamento do imóvel
FILHOS = 2
EDUCACAO_POR_FILHO = 75_000    # escola e faculdade, por filho, em valores de hoje
RESERVAS = 100_000             # aplicações que a família pode usar

# A conta
manter = DESPESA_MENSAL * 12 * ANOS_PROTECAO
educacao = EDUCACAO_POR_FILHO * FILHOS
capital = manter + SALDO_FINANCIAMENTO + educacao - RESERVAS

DADOS = dict(
    renda_mensal=RENDA_MENSAL,
    despesa_mensal=DESPESA_MENSAL,
    peso_despesa=DESPESA_MENSAL / RENDA_MENSAL,
    anos_protecao=ANOS_PROTECAO,
    saldo_financiamento=SALDO_FINANCIAMENTO,
    filhos=FILHOS,
    educacao_por_filho=EDUCACAO_POR_FILHO,
    educacao=educacao,
    reservas=RESERVAS,
    reservas_desconto=-RESERVAS,
    manter=manter,
    capital=capital,
    anos_de_renda=capital / (RENDA_MENSAL * 12),
)
