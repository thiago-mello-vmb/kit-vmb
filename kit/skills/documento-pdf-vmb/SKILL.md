---
name: documento-pdf-vmb
description: Faz documentos A4 no padrão visual da VMB Invest (apostila, estudo de caso, relatório, guia, cartilha, comunicado) a partir de um texto em Markdown. Na mesma execução sai o HTML para ler na tela e o PDF A4 para mandar, com a mesma data, capa com o logo, cabeçalho corrido e número de página, e uma conferência automática (página com sobra em branco, data igual nos dois, termos proibidos, travessão, nome de cliente que escapou). Use quando a pessoa pedir "faz uma apostila", "gera o PDF desse estudo", "relatório em PDF", "monta uma cartilha", "faz um guia para o cliente", "transforma isso num documento", "manda em PDF" ou um comunicado formal. Também ensina a juntar, dividir e girar páginas de PDF. Não use para deck, palestra ou slides (skill apresentacao-padrao-vmb, que gera o próprio PDF 16:9), para painel ou dashboard (skill painel-padrao-vmb; PDF só se pedirem) nem para a análise dos números (skill analise-de-dados-vmb).
---

# Documento em PDF no padrão VMB

Esta skill transforma um texto em Markdown num documento A4 com cara de material profissional da VMB: capa com o logo, coluna de leitura limpa, tabelas finas, caixas de recado e premissas, cabeçalho corrido com o título e número de página. O mesmo comando grava o **HTML** (para ler na tela, inclusive no celular) e o **PDF** (para mandar), sempre juntos e com a mesma data.

A técnica vem das apostilas e dos estudos feitos na Estratégia e Risco da VMB (Thiago Dias) entre outubro e novembro de 2026. As regras da seção 11 custaram uma correção cada uma: siga todas.

## 1. Quando usar

| Pedido | Caminho |
|---|---|
| Apostila, estudo de caso, relatório, guia, cartilha, comunicado | Esta skill |
| Deck, palestra, slides | Skill `apresentacao-padrao-vmb`. O PDF do deck sai de lá, pela função `gerar_pdf` do `closerbase.py` (16:9, uma página por slide). Não passe deck por aqui. |
| Painel ou dashboard | Skill `painel-padrao-vmb`. O painel fica em HTML. PDF só se pedirem (seção 9). |
| "O que esses números mostram?" | Skill `analise-de-dados-vmb`. Se a análise virar um relatório para mandar, o texto final pode vir para cá. |
| Juntar, dividir ou girar um PDF que já existe | Seção 10 |
| Word (.docx) ou PowerPoint (.pptx) pedidos com esse nome | As skills `docx` ou `pptx`, se existirem na sessão |

## 2. O que tem na skill

```
documento-pdf-vmb/
  SKILL.md                 este arquivo
  scripts/
    documento.py           Markdown -> <nome>.html e <nome>.pdf (A4), na mesma execução
    confere_pdf.py         confere o PDF e o HTML e tira a foto de cada página
  assets/
    logo-vmb-preta.png     logo para fundo claro
    logo-vmb-branca.png    logo para a capa escura
  exemplo/
    exemplo.md             guia fictício de 5 páginas que usa todos os recursos
    calculo.py             os números do exemplo, num lugar só
    etapas.svg             figura do exemplo
```

**Requisitos:** o Python do kit (`~/.venvs/kit-vmb/bin/python`, com `markdown` e `pymupdf`) e o Google Chrome. Se o Chrome não estiver no lugar padrão do Mac, defina `CHROME=/caminho/do/chrome`. As fontes Montserrat e Inter vêm do Google Fonts na hora de gerar; sem internet, o documento sai com as fontes do sistema (Avenir Next e Helvetica Neue), sem quebrar.

## 3. Teste rápido (alguns segundos)

```bash
PY="${PY:-$HOME/.venvs/kit-vmb/bin/python}"; [ -x "$PY" ] || PY=python3
SK="$HOME/.claude/skills/documento-pdf-vmb"
"$PY" "$SK/scripts/documento.py" "$SK/exemplo/exemplo.md" /tmp/teste-documento
"$PY" "$SK/scripts/confere_pdf.py" /tmp/teste-documento/exemplo.pdf
```

Esperado: `exemplo.html` e `exemplo.pdf` com 5 páginas, e `Resultado: OK`. As fotos ficam em `/tmp/teste-documento/exemplo-paginas/`. Abra `visao-geral.png` com a ferramenta Read para ver as 5 páginas de uma vez.

## 4. O fluxo

1. **Feche o formato e o público antes de escrever.** Pergunte só o que ainda não foi dito, de preferência em múltipla escolha:
   - que tipo de documento é (guia, apostila, estudo, relatório, cartilha, comunicado);
   - para quem (cliente, assessor, especialista, sócio) e se sai da VMB ou fica dentro;
   - o que a pessoa deve saber ou fazer depois de ler;
   - o tamanho. **Enxuto é o padrão:** de 2 a 6 páginas. O completo vai como apêndice;
   - se tem conta e se é um caso real.
2. **Premissas antes da conta.** Todo documento com conta abre a parte da conta com o bloco `> [!premissas]` ("Premissas desta conta"): renda, prazos, taxas, o que entra e o que fica de fora. Mostre as premissas à pessoa e **confirme antes de calcular**. Nunca invente número: se faltar, pergunte.
3. **Números com origem única.** Os números moram num `calculo.py` (com o dicionário `DADOS`) ou num `.json`. No texto e nas tabelas, cada um entra como `{{chave|formato}}`. Nunca digite o mesmo número duas vezes. Mudou uma premissa, muda no `calculo.py` e gera de novo.
4. **Caso real: anonimize em 2 passos.**
   - Passo 1, no Markdown: troque o nome e tudo o que identifica (profissão rara, cidade pequena, data exata, valor de apólice, empresa).
   - Passo 2, depois de gerar: rode o `confere_pdf.py` com `--proibido "Nome Real"` (e um `--proibido` para cada outro dado). O nome real não pode aparecer no HTML nem no PDF.
5. **Escreva o Markdown** (seções 5 e 6). Frases curtas, um assunto por parágrafo, termo técnico explicado na primeira vez, formato brasileiro (R$ 1.234,56; 12,3%; 31/12/2026).
6. **Gere:**
   ```bash
   "$PY" "$SK/scripts/documento.py" documento.md <pasta de saída>
   ```
   Opções: `--nome NOME` para o nome dos arquivos; `--dados calculo.py` se não estiver no cabeçalho.
7. **Confira** (seção 8): rode o `confere_pdf.py` e **olhe as fotos** com a ferramenta Read: `visao-geral.png`, depois a capa, uma página de texto, uma com tabela, toda página marcada em vermelho e as fotos da tela (`tela-1280.png` e `tela-390.png`).
8. **Corrija no Markdown ou no `calculo.py`**, nunca no HTML nem no PDF, e gere de novo. Os dois arquivos saem sempre juntos.
9. **Entregue** o HTML e o PDF juntos, dizendo: quantas páginas, a data, o que a conferência mostrou e o que ficou para a pessoa decidir.

## 5. O cabeçalho do Markdown

O arquivo começa com um cabeçalho entre `---`. Linha que começa com `#` é comentário.

```
---
titulo: Como funciona o seguro de vida
subtitulo: Guia para o cliente: para que serve, o que cobre e quanto contratar
tipo: Guia
autor: Estratégia e Risco · VMB Invest
publico: Cliente pessoa física
data: 31/12/2026
rodape: VMB Invest · Material informativo. Não é proposta de seguro.
dados: calculo.py
---
```

| Campo | Para quê |
|---|---|
| `titulo` (obrigatório) | Capa, cabeçalho de toda página e título da aba do navegador. Curto. |
| `subtitulo` | Linha abaixo do título, na capa. |
| `tipo` | Rótulo acima do título e no cabeçalho: Guia, Apostila, Estudo de caso, Relatório, Cartilha, Comunicado. |
| `autor` (ou `area`) | "Feito por", na capa. |
| `publico` | "Para", na capa. |
| `data` | Data curta (31/12/2026). Sem ela, vale a data de hoje. |
| `rodape` | Rodapé de toda página e aviso da capa. Para cliente: "Material informativo. Não é proposta de seguro." Padrão: "VMB Invest". |
| `capa` | `clara` (padrão: imprime bem), `escura` (marinho, para material de evento ou de marca) ou `compacta` (o título abre a 1ª página, sem página só de capa: **use em comunicado e em documento de 1 ou 2 páginas**). |
| `sumario` | `sim` põe o sumário com o número da página. Use a partir de umas 8 páginas. |
| `secao_em_pagina_nova` | `sim` abre cada seção (`##`) em página nova, com filete ciano. Para apostila. |
| `dados` | O arquivo dos números (`calculo.py` ou `.json`), ao lado do `.md`. |

## 6. Os recursos do Markdown

| Escreva | Sai |
|---|---|
| `## 1. Título` | Seção, com o número em ciano. Vai para o sumário. (`#` no corpo também vira seção.) |
| `### Título` | Subseção. |
| `**negrito**` | Negrito na cor da tinta. |
| `==destaque==` | Texto em ciano escuro. Pouco: o termo novo, o número que importa. |
| `- item` e `1. item` | Lista. Sublista com 2 a 4 espaços. |
| `> frase` | Citação: frase-chave, maior, com filete ciano. Uma por seção, no máximo. |
| `> [!recado] Título` e as linhas seguintes com `>` | Caixa ciano claro com filete ciano: o recado principal. Título opcional. |
| `> [!nota] Título` | Caixa branca com contorno fino e filete escuro: explicação de apoio. |
| `> [!premissas]` | Caixa "Premissas desta conta" (o título já vem). |
| Tabela Markdown; `---:` na linha de baixo do cabeçalho | Tabela fina; `---:` alinha a coluna à direita (use em valores). Tabela curta não se divide entre páginas; a longa divide e repete o cabeçalho. |
| Parágrafo que começa com `Fonte:` | Linha de fonte, pequena e cinza, logo abaixo da tabela ou do trecho. |
| `![Legenda.](grafico.png)` | Figura embutida no arquivo, com a legenda embaixo. PNG, JPG, SVG ou WEBP, ao lado do `.md`. Para reduzir: `![Legenda.](grafico.png){: style="width:60%"}`. |
| `[[quebra]]` sozinho na linha | Página nova no PDF. Na tela não aparece. |
| `{{capital\|brl0}}` | Número do arquivo de dados, já formatado. |

**Formatos dos números:**

| Formato | Valor no `calculo.py` | Sai |
|---|---|---|
| `brl` | `1234.5` | R$ 1.234,50 |
| `brl0` | `1010000` | R$ 1.010.000 |
| `pct` | `0.667` (fração) | 66,7% |
| `pct0` | `0.667` | 67% |
| `num`, `num1`, `num2` | `4.68` | 5; 4,7; 4,68 |
| `data` | `"2026-12-31"` | 31/12/2026 |
| sem formato | inteiro ou texto | 1.234 ou o texto |

Valor negativo sai com o sinal antes: `-R$ 100.000`. Chave que falta no arquivo de dados interrompe a geração e mostra a lista do que falta.

## 7. A régua visual

**Página:** A4. Margens de 24 mm em cima e dos lados e 20 mm embaixo. No alto, o título à esquerda e o tipo com a data à direita, sobre uma linha fina; embaixo, o rodapé à esquerda e "3 de 8" à direita. A capa não tem margem nem cabeçalho.

**Cores** (as da marca, as mesmas da memória do kit):

| Papel | Cor |
|---|---|
| Tinta (títulos, negrito) | `#16232F` |
| Texto | `#33424E` |
| Apoio (fonte, legenda, cabeçalho) | `#6B7A86` |
| Linha | `#DCE3E8` |
| Ciano (filete, número da seção, régua da capa) | `#12B6D3` |
| Ciano escuro (destaque no texto, rótulo da capa) | `#077A8E` |
| Ciano claro (fundo do recado) | `#E3F6FA` |
| Escuro (capa escura) | `#111A21` |

**Letras:** Montserrat 600 nos títulos; Inter no texto. Pesos de 400 a 700.

| Elemento | No PDF | Na tela |
|---|---|---|
| Texto | Inter 10,4 pt, entrelinha 1,52 | Inter 17 px, entrelinha 1,65 |
| Título da capa | Montserrat 30 pt | 2 a 2,5 rem |
| Seção (`##`) | Montserrat 15 pt; em página nova, 19 pt com filete ciano de 1,1 mm em cima | 1,5 rem, com linha fina em cima |
| Subseção (`###`) | Montserrat 11,5 pt | 1,12 rem |
| Tabela | Inter 9 pt; cabeçalho em 600 com linha de tinta; linhas de 1 px `#DCE3E8` | 0,9 rem |
| Fonte, legenda, cabeçalho e rodapé | Inter 7,5 a 8 pt, cor de apoio | 0,8 rem |

**Tela:** coluna de leitura de uns 66 caracteres (39 rem), fundo branco, logo no topo, a mesma abertura da capa em versão compacta e o sumário com link para cada seção.

**Capa:** logo em cima à esquerda; o traço ciano inclinado do V do logo no canto de cima à direita; tipo, título, régua ciano e subtítulo na metade de baixo; "Feito por", "Para" e "Data" numa faixa no pé, com o aviso do rodapé.

**Nunca:** sombra borrada (vira bloco cinza no PDF), canto arredondado (exceção: círculo de passo numa figura), vidro, neon, roxo, bege, serifa, emoji ou ícone cheio, maiúsculas espaçadas como rótulo, fundo listrado em tabela, cor de destaque que não seja o ciano.

## 8. A conferência antes de entregar

```bash
"$PY" "$SK/scripts/confere_pdf.py" <pasta>/documento.pdf [--proibido "Nome Real"] [--limite 0.25]
```

O script mostra `CORRIGIR` (não entregue assim) e `aviso` (olhe e decida). Ele confere:

- **Páginas e sobra:** quanto de cada página ficou em branco embaixo. Acima de 25% no meio do texto é para corrigir. Fim de documento e página antes de `[[quebra]]` ou de seção em página nova aparecem como "esperadas". Página em branco é sempre erro.
- **PDF e HTML juntos:** a mesma data, o mesmo carimbo de geração e toda seção do HTML presente no PDF. Se falhar, o PDF é de outra versão: gere de novo.
- **Vocabulário:** "closer", "CRM" (o registro do médico, como CRM-RJ, só gera aviso) e "blindagem patrimonial"; travessão (—) como pontuação.
- **Termos pedidos** com `--proibido`: o nome real do cliente, a empresa, o CPF.
- **Avisos:** número fora do formato brasileiro, palavra com cara de IA ("robusto", "alavancar", "crucial"...), valor em R$ sem o bloco "Premissas desta conta", HTML acima de 5 MB.
- **Fotos:** `<nome>-paginas/pagina-01.png...`, `visao-geral.png` (página com sobra marcada em vermelho) e a tela em 1280 e 390 px de largura.

**Corrigir sobra:** ponha o texto antes da tabela ou da figura, reduza a figura (`{: style="width:70%"}`), encurte, junte duas seções curtas ou tire um `[[quebra]]`. Tabela longa que não cabe pode dividir: ela repete o cabeçalho na página seguinte.

**Checklist (além do script):**

- [ ] O formato e o público combinados estão atendidos, e o tamanho é o enxuto.
- [ ] Premissas no topo da conta, confirmadas com a pessoa.
- [ ] Todo número vem do `calculo.py` (ou do `.json`); nenhum digitado à mão no texto.
- [ ] Caso real anonimizado nos 2 passos.
- [ ] Olhei a visão geral, a capa, uma página de texto, uma de tabela e a tela no celular.
- [ ] `confere_pdf.py`: `Resultado: OK`.

## 9. Quando o PDF sai de outro lugar

- **Deck ou palestra:** o PDF sai da skill `apresentacao-padrao-vmb` (`gerar_pdf` do `closerbase.py`), em 16:9, uma página por slide. Esta skill não monta slide.
- **Painel:** o produto é o HTML. Se pedirem PDF, imprima o HTML pronto com o mesmo Chrome e confira as fotos:
  ```bash
  "$PY" "$SK/scripts/documento.py" --imprimir painel.html painel.pdf --paisagem
  "$PY" "$SK/scripts/confere_pdf.py" painel.pdf --limite 1
  ```
  O `--imprimir` põe A4 (deitado com `--paisagem`, margem de 10 mm) e mantém os caminhos relativos da página. Se a página já tem as próprias regras de impressão (`@page`), valem as dela.
- **PDF de seguradora ou de terceiros** (condições gerais, proposta): não refaça. Use o original e, se precisar, junte ou recorte (seção 10).

## 10. Juntar, dividir e girar PDF

Com o PyMuPDF do kit (`import fitz`). As páginas contam a partir de 0.

```python
import fitz
# juntar
junto = fitz.open()
for p in ["capa.pdf", "estudo.pdf", "condicoes.pdf"]:
    junto.insert_pdf(fitz.open(p))
junto.save("junto.pdf")

# separar as páginas 2 a 4
d = fitz.open("estudo.pdf"); parte = fitz.open(); parte.insert_pdf(d, from_page=1, to_page=3); parte.save("parte.pdf")

# girar a página 3
d = fitz.open("estudo.pdf"); d[2].set_rotation(90); d.save("girado.pdf")
```

Se a sessão tiver a skill `pdf`, ela também faz isso, e mais: formulário, marca d'água, OCR. Depois de juntar, confira as páginas com `confere_pdf.py junto.pdf --limite 1` (a comparação de data com o HTML vale só para o PDF que o `documento.py` gerou).

## 11. Erros que já custaram correção

- **Saiu um PDF velho.** O HTML estava certo e o PDF era de uma versão anterior. Por isso os dois saem do mesmo comando, e o `confere_pdf.py` compara a data, o carimbo de geração e as seções. Nunca gere um só.
- **Página com sobra em branco.** Uma apostila tinha 8 de 25 páginas com sobra grande: figura ou tabela que não cabia pulava para a página seguinte e deixava um buraco. Por isso a sobra é medida por código e a frase que apresenta a tabela vai junto com ela.
- **Documento comprido demais.** Enxuto por padrão; o completo vai como apêndice, no fim, depois de um `[[quebra]]`.
- **Conta com premissa errada, descoberta depois.** As premissas vêm escritas no topo, em "Premissas desta conta", e são confirmadas antes de calcular.
- **O mesmo número diferente em dois lugares.** Origem única: `calculo.py` e `{{chave|formato}}`.
- **Nome de cliente que escapou.** Anonimize em 2 passos: troque no Markdown e procure o nome no HTML e no PDF com `--proibido`.
- **Formato americano.** R$ 1,234.56, 12.3% e 2026-12-31 não. Use R$ 1.234,56, 12,3% e 31/12/2026.
- **Confiar no arquivo sem olhar.** O script não vê feiura: olhe as fotos, página por página.
- **Página em branco.** Duas quebras seguidas. O gerador já junta `[[quebra]]` com seção em página nova; não ponha dois `[[quebra]]` seguidos.
- **Texto dentro de imagem SVG não usa Montserrat nem Inter** (a imagem não carrega as fontes da página; usa as do sistema). Tabela vai como tabela de Markdown, nunca como imagem.
- **Caminho com acento e espaço** falha no Chrome sem janela, e **outro Chrome aberto** travava a impressão. O script já copia para uma pasta temporária de nome simples e usa um perfil próprio do Chrome. Não "simplifique" isso.
- **O PDF lista as fontes como "Type 3".** É normal: o Chrome embute assim as fontes do Google. O texto continua selecionável e pesquisável.

## 12. Linguagem e compliance

- Português do Brasil, frases curtas, sem jargão. Termo técnico explicado na primeira vez.
- Sem travessão (—) como pontuação: use ponto, vírgula ou dois-pontos. Meia-risca só em intervalo (2003–2011).
- Sem palavras com cara de IA: "robusto", "alavancar", "mergulhar", "potencializar", "crucial", "vale ressaltar", "não é apenas X, é Y".
- Vocabulário da VMB: "especialista", nunca "closer"; "Sistema VMB", nunca "CRM"; nunca "blindagem patrimonial"; lei sempre pelo número (Lei 15.040/2024).
- Material que sai da área ou vai ao cliente: sem comissão, repasse ou remuneração; sem número interno da VMB (P.A., custódia, conversão, metas, produção); sem promessa de rentabilidade. Explicar como um produto funciona pode; recomendar "contrate X" não.
- Cliente sempre anonimizado. Print de portal ou de sistema, sempre borrado onde houver nome, CPF, número de proposta ou de apólice e valor.
