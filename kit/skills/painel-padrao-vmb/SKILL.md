---
name: painel-padrao-vmb
description: >-
  Monta, atualiza e dá acabamento a painéis (dashboards) no padrão visual da VMB
  Invest, a "moldura VMB": um arquivo HTML único, com claro e escuro, número
  herói, gráficos na paleta validada, formato brasileiro e números conferidos
  com a fonte. Use quando a pessoa pedir "monta um painel", "faz um dashboard
  da produção", "quero acompanhar isso no celular", "atualiza o painel com os
  números do mês", "fecha o painel do mês", "dá um acabamento no painel", ou um
  painel para os sócios, os especialistas, os assessores ou o back-office. Não
  use para descobrir o que os números dizem (tendência, correlação, projeção:
  skill analise-de-dados-vmb), para apresentação ou palestra
  (apresentacao-padrao-vmb), para relatório ou apostila em PDF
  (documento-pdf-vmb) nem para só editar uma planilha.
---

# Painel no padrão VMB

O padrão de painel da VMB Invest foi aprovado na Estratégia e Risco em 08/11/2026, depois de seis versões, e ganhou regras de acessibilidade em 19/11/2026. Esta skill leva o pedido até o padrão e garante que nenhum passo seja pulado.

`SKILL` = `~/.claude/skills/painel-padrao-vmb`

**Sempre, antes de qualquer outra coisa,** leia `SKILL/references/regras.md` (as 21 regras: ficha, números, arquivo, gráficos, entrega) e `SKILL/references/DESIGN.md` (a moldura VMB: cores, letras, peças, movimento, celular). Não monte de memória.

## O que tem aqui

| Arquivo | Para quê |
|---|---|
| `references/regras.md` | As 21 regras de conteúdo e método |
| `references/DESIGN.md` | O visual aprovado, com as cinco versões recusadas e o porquê |
| `references/ficha-do-painel.md` | As perguntas que vêm antes do painel |
| `references/prompt-01-montar.md` | A especificação de um painel novo, região por região |
| `references/prompt-02-atualizar.md` | O fechamento do mês: troca os números sem mexer no design |
| `references/prompt-03-acabamento.md` | O pedido de acabamento, organizado por área |
| `modelo/painel-exemplo.html` | O painel aprovado, com dados fictícios. **É o ponto de partida** |
| `modelo/design-system.html` | O catálogo vivo das peças, com claro e escuro |
| `modelo/vmb-moldura.css` | Só o CSS do padrão, para uma página nova |
| `modelo/logos/` | Logo preto (claro) e branco (escuro) |
| `scripts/fotos.sh` | Fotos de página inteira: computador e celular, claro e escuro |

## 1. Qual é o pedido

| Pedido | Caminho |
|---|---|
| Painel novo ("monta um painel", "quero acompanhar X") | Seção 2 inteira |
| Números novos num painel pronto ("fecha o painel de outubro") | Seção 3 |
| Acabamento ou ajustes ("dá um acabamento", "tira esses badges") | Seção 4 |
| A pergunta é o que os números dizem (tendência, correlação, projeção) | Rode antes a skill `analise-de-dados-vmb`. O painel mostra a conclusão que a análise sustenta |

## 2. Painel novo

1. **Ficha, numa rodada só.** Procure antes na conversa o que já foi dito. Pergunte só o que falta, com perguntas de múltipla escolha (até 4, cada uma com uma opção recomendada):
   - para quem é e qual decisão sai dele;
   - o **número herói** (um só);
   - de onde vêm os dados e de quando são; de quanto em quanto tempo muda;
   - onde salvar (sugira uma pasta no Drive da área: `Painéis/<nome do painel>/`).

   O que a pessoa não responder vira suposição, escrita na ficha e dita na entrega.
2. **Dados.**
   - Planilha ou CSV: leia e diga em uma linha o que entendeu (período, granularidade, colunas, linhas). Ambíguo, pergunte antes.
   - Sistemas com login (Sistema VMB, Hub, portal de seguradora): só leitura. A pessoa exporta ou faz o login; o Claude nunca digita senha nem altera nada.
   - **Dado com cliente fica no Mac**, em `~/Documents/Análises VMB/<AAAA-MM-DD>_<assunto>/`. Na pasta do painel entra só o dado agregado, sem nome, CPF, e-mail ou telefone. Comissão e repasse só em painel interno, e só se a pessoa pedir por escrito.
3. **Pasta do painel.** Crie a pasta, copie para ela o `modelo/painel-exemplo.html` (com o nome do painel), salve a ficha preenchida (`Ficha do painel.md`, a partir de `references/ficha-do-painel.md`) e ponha o dado agregado em `dados/`.
4. **Montar.** Use `references/prompt-01-montar.md` como especificação: esqueleto, conteúdo linha por linha, matemática obrigatória, comportamento, proibições e checklist.
   - Parta do exemplo e troque `DADOS`, títulos e peças. Copie, não recrie.
   - Troque a área na barra do topo (no exemplo, "Estratégia e Risco") pela área de quem pediu, e a fonte e a data do rodapé pelas dos dados reais.
   - Em etapas, mostrando cada uma (Regra 12): esqueleto, gráficos bloco a bloco, interação, acabamento.
5. **Conferir os números** (Regra 5): bata o número herói e mais dois com a fonte. Se algum não bater, não entregue.
6. **Conferir na tela** (Regra 21).
   - Fotos de página inteira: `zsh SKILL/scripts/fotos.sh "<painel.html>" "<pasta temporária>"`, e olhe cada foto. O script desliga a animação (senão os números saem no meio da contagem) e põe o celular num quadro de 390px.
   - Se a sessão tiver o navegador do app, abra o painel nele para conferir clique, tabela, teclado (Tab: anel de foco em todo botão) e a largura de 320px. Arquivo local abre no claro: troque o modo pelo botão Claro / Escuro do próprio painel.
   - Confira o logo (≈ 8,5 : 1, nítido), os títulos verdadeiros, nada cortado ou sobreposto, nenhum gráfico vazio.
   - **Números que se cruzam entre blocos** ("faltam X" num lugar e "precisam somar Y" em outro) partem da mesma base, ou a diferença vem escrita. Foi o bloqueante do primeiro painel real.
7. **Revisão independente.** Se puder abrir um subagente, peça a ele que olhe só as fotos, o `regras.md` (Regra 21 e checklist) e o `DESIGN.md`.
   - Ele não edita nada e devolve a lista: **bloqueante** (corte, número errado, dado pessoal, contraste ruim, logo deformado), **importante** ou **opcional**.
   - Corrija os bloqueantes e confira só os blocos corrigidos. Uma rodada de revisão e uma de conferência; se o bloqueante persistir, pare e diga à pessoa.
8. **Entrega** (Regra 19), em até 8 linhas: o que entrou em cada bloco, os 3 números conferidos (painel × fonte), o que ficou de fora e o que precisa de atenção.
   - Por padrão, o arquivo HTML único, com logo e imagens embutidos. Vai por WhatsApp, e-mail ou reunião e abre com dois cliques.
   - Página do Claude (link privado): ofereça em uma linha. Ver o guia `~/.claude/vmb/guias/paginas-para-compartilhar.md`.
   - Painel que se atualiza sozinho (servidor, login, banco de dados) é outro projeto, da Tecnologia (Regra 20).

## 3. Números novos num painel pronto

Siga `references/prompt-02-atualizar.md`:
- mexa só em `DADOS` e nos textos com número;
- recalcule os totais a partir das linhas;
- atualize a data no cabeçalho e no rodapé;
- coluna nova ou renomeada: pergunte antes.

Confira os 3 números e faça as fotos (passos 5 e 6). A revisão independente é opcional.

## 4. Acabamento e ajustes

- Com 2 ajustes pequenos ou menos, pergunte se há mais para a mesma leva (Regra 13).
- Junte tudo por área, como em `references/prompt-03-acabamento.md`.
- Depois, passos 5 a 7.
- **O padrão é da casa** (Regra 14): a mudança aprovada vale para este painel. Não mude o `DESIGN.md` da skill. Se parecer boa para todos, diga na entrega, em uma linha, para a pessoa levar à Estratégia e Risco.

## 5. Uma página que não é painel

Para uma página no visual VMB que não é painel (um resumo, um catálogo, uma lista com filtros), use `modelo/vmb-moldura.css` e copie o HTML da peça que quiser do `modelo/design-system.html`. As regras de cor, letra, claro e escuro e movimento do `DESIGN.md` valem igual.

## 6. Regras que não mudam

- Nada inventado: bloco sem dado mostra "Nenhum dado no período"; projeção é tracejada e escrita.
- Formato brasileiro: R$ 1.234,56 · R$ 1,2 mi · 12,3% · p.p. · 31/12/2026 · ▲ 18% vs. ...
- "Sistema VMB", nunca "CRM". "Especialista", nunca "closer". Título de bloco diz a conclusão, e a conclusão precisa ser verdade nos números.
- Gráfico solto para um slide ou relatório não é painel: faça na skill do material (apresentação ou documento), com as mesmas cores da paleta de gráfico do `DESIGN.md`.

## Teste rápido da instalação

```bash
zsh ~/.claude/skills/painel-padrao-vmb/scripts/fotos.sh ~/.claude/skills/painel-padrao-vmb/modelo/painel-exemplo.html /tmp/teste-painel
```

Devem sair 4 fotos (computador e celular, claro e escuro) e as partes do celular. Olhe a `desktop-claro.png`: é o padrão.
