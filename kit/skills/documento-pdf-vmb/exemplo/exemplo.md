---
titulo: Como funciona o seguro de vida
subtitulo: Guia para o cliente: para que serve, o que cobre, quanto contratar e como é a contratação
tipo: Guia
autor: Estratégia e Risco · VMB Invest
publico: Cliente pessoa física
rodape: VMB Invest · Material informativo com exemplo fictício. Não é proposta de seguro.
sumario: sim
secao_em_pagina_nova: não
dados: calculo.py
# data: 31/12/2026      (sem data, vale a de hoje)
# capa: escura          (tire o # para a capa marinho)
---

## 1. Para que serve

O seguro de vida existe para que a família mantenha o padrão de vida quando falta a renda de quem a sustenta. Se a pessoa segurada morre ou fica inválida, a seguradora paga um valor combinado, o ==capital segurado==, a quem ela escolheu: os ==beneficiários==.

Três pontos fazem diferença na hora de decidir:

- **O dinheiro não espera o inventário.** A seguradora paga direto aos beneficiários, no prazo das condições gerais, depois de receber os documentos.
- **Não entra no inventário.** Pela Lei 15.040/2024, que rege o contrato de seguro, o capital do seguro de vida não é herança e não paga as dívidas de quem faleceu.
- **Quem recebe é escolha sua.** Você indica os beneficiários e pode mudar a indicação quando quiser.

> [!recado] Em uma frase
> O seguro de vida mantém de pé o plano da família, mesmo sem a renda de quem a sustenta.

Fonte: Lei 15.040/2024, que rege o contrato de seguro no Brasil (e revogou os artigos de seguro do Código Civil); Susep, a autarquia que fiscaliza as seguradoras.

## 2. As coberturas mais comuns

Uma apólice, o contrato do seguro, junta várias coberturas. Cada uma paga numa situação diferente.

| Cobertura | O que paga | Para quem costuma fazer sentido |
|---|---|---|
| Morte | O capital aos beneficiários | Quem tem dependentes ou dívidas |
| Invalidez permanente | O capital ao próprio segurado | Quem vive da própria renda |
| Doenças graves | Um valor no diagnóstico de câncer, infarto, AVC e outras | Quem quer fôlego para o tratamento |
| Diária por incapacidade temporária (DIT) | Uma diária enquanto a pessoa não pode trabalhar | Profissional liberal e autônomo |
| Assistência funeral | O funeral, organizado pela seguradora | Todos |

Fonte: condições gerais das seguradoras. Cada produto tem as próprias regras de carência e de exclusão.

### O que o seguro não cobre

Toda apólice lista as ==exclusões==: as situações em que a seguradora não paga. As mais comuns são a doença que já existia e não foi declarada e o ato feito de propósito para receber o seguro. Leia as condições gerais antes de assinar.

## 3. Quanto de capital contratar

> [!premissas]
> - Família fictícia: um casal com {{filhos}} filhos em idade escolar.
> - Despesa da família: {{despesa_mensal|brl0}} por mês, {{peso_despesa|pct}} da renda de {{renda_mensal|brl0}}.
> - Tempo para a família se reorganizar: {{anos_protecao}} anos.
> - Financiamento do imóvel em aberto: {{saldo_financiamento|brl0}}.
> - Educação dos filhos até o fim da faculdade: {{educacao|brl0}}.
> - Reservas que a família já tem e pode usar: {{reservas|brl0}}.
> - Valores de hoje, sem inflação e sem rendimento.

A conta soma o que a família precisaria e desconta o que ela já tem.

| Parte da conta | Valor |
|---|---:|
| Manter o padrão de vida por {{anos_protecao}} anos | {{manter|brl0}} |
| Quitar o financiamento | {{saldo_financiamento|brl0}} |
| Garantir a educação dos filhos | {{educacao|brl0}} |
| Menos as reservas da família | {{reservas_desconto|brl0}} |
| **Capital sugerido** | **{{capital|brl0}}** |

Com essas premissas, o capital sugerido é de **{{capital|brl0}}**, cerca de {{anos_de_renda|num1}} anos da renda da família. O passo a passo está no apêndice.

> [!nota] Por que a conta é feita com os seus números
> Duas famílias com a mesma renda podem precisar de capitais bem diferentes. Mudam a conta: quantas pessoas dependem da renda, as dívidas, os planos para os filhos e o que já foi guardado.

## 4. Como é a contratação

![Do primeiro contato à apólice: as cinco etapas da contratação.](etapas.svg)

1. **Conversa.** Entender a família, a renda e os planos.
2. **Estudo.** A conta do capital, com as premissas escritas, e a comparação entre seguradoras.
3. **Proposta e DPS.** A proposta é o documento que você assina. A DPS, declaração pessoal de saúde, é o questionário sobre a sua saúde que vai junto.
4. **Análise da seguradora.** Ela pode pedir exames ou mais informações.
5. **Apólice.** Aprovada a proposta, a apólice é emitida e a proteção começa a valer.

> Responda a DPS com calma e por completo. Uma doença omitida pode levar a seguradora a negar o pagamento no futuro.

[[quebra]]

## 5. Perguntas frequentes

### Posso mudar os beneficiários depois?

Sim. Basta pedir à seguradora, a qualquer momento, enquanto o seguro estiver em vigor.

### O valor da parcela muda com o tempo?

Depende do produto. Em alguns, a parcela sobe com a idade. Em outros, ela é fixa e corrigida só pela inflação. O estudo mostra as duas opções lado a lado.

### Quem já tem seguro pelo trabalho precisa de outro?

Muitas vezes, sim. O seguro da empresa costuma ter capital baixo e acaba quando a pessoa sai do emprego. Compare o que ele cobre com a conta da família.

## Apêndice: a conta passo a passo

| Parte | Como foi calculada | Valor |
|---|---|---:|
| Padrão de vida | {{despesa_mensal|brl0}} por mês × 12 meses × {{anos_protecao}} anos | {{manter|brl0}} |
| Financiamento | Saldo devedor informado pela família | {{saldo_financiamento|brl0}} |
| Educação | {{educacao_por_filho|brl0}} por filho × {{filhos}} filhos | {{educacao|brl0}} |
| Reservas | Aplicações que podem ser usadas | {{reservas_desconto|brl0}} |
| **Capital sugerido** | **Soma das linhas acima** | **{{capital|brl0}}** |

Fonte: exemplo fictício, feito só para mostrar o método. Os números de cada família saem da conversa com o especialista.
