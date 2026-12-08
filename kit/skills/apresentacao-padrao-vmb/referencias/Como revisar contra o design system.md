# Como revisar um deck contra o design system

**Origem.** O método de auditoria final de um curso de sites da Asimov (estudado em 10/11/2026): roda por último, confere a peça inteira contra o design system e corrige só o que desviou, sem inventar linguagem visual nova. O revisor visual que não edita nada vem do curso "Claude Avançado", da mesma escola. Primeira aplicação na VMB: a palestra "Eu tinha outros planos", em 14/11/2026.

Nos comandos, `$PY` é o Python do kit (`~/.venvs/kit-vmb/bin/python`) e `$SK` é a pasta da skill (`~/.claude/skills/apresentacao-padrao-vmb`).

## As peças

| Arquivo (na skill) | Para quê |
|---|---|
| `referencias/DESIGN - palestra com fotos.md` e `referencias/DESIGN - decks de informação.md` | As réguas: cores, tipos, papéis, componentes, fotos, movimento e o que nunca mudar. No fim de cada uma, o bloco de regras que o script lê |
| `motor/audita_ds.py` | A conferência automática contra a régua. Não corrige nada, só aponta |
| `motor/checa.py` | Mede a folga de cada slide e acha corte (inclusive célula de tabela com reticências) |
| `motor/render_pdf.py` | Renderiza as páginas do PDF em PNG, para olhar |

## Passo a passo

1. **Gere o deck** com o gerador dele (`"$PY" build_<nome>.py saida.html saida.pdf`).

2. **Rode a conferência completa**, com as fotos de cada slide, a checagem de estouro no Chrome e as folhas de contato. As fotos vão para uma pasta temporária, não para o Drive:

   ```
   "$PY" "$SK/motor/audita_ds.py" "<régua do deck>.md" saida.html --tela <pasta das fotos> --relatorio <relatório.md>
   "$PY" "$SK/motor/checa.py" saida.html
   ```

3. **Chame o revisor visual** (um subagente, com o prompt da seção abaixo). Ele olha as fotos contra o DESIGN.md e não edita nada.

4. **Corrija só o que desviou**, no gerador do deck. Siga a ordem das fontes da verdade do DESIGN.md:
   - não mexa no texto, na ordem, nas fotos nem no número de slides;
   - não mexa no `closerbase.py` para resolver um desvio de um deck só;
   - se o desvio parecer melhor que o padrão, não corrija: aponte e pergunte ao palestrante.

5. **Gere de novo e rode o passo 2 outra vez.** Só termina com zero bloqueante e com as fotos dos slides alterados conferidas lado a lado (antes e depois).

6. **Entregue um changelog curto:** o que foi corrigido, o que já estava certo e o que ficou para o palestrante decidir.

## Os níveis

- **Bloqueante:** `position:relative` inline no `<section>`, cor fora da paleta em mais de dois slides, fonte fora, texto que estoura, sai do slide ou fica cortado. Não publica com bloqueante.
- **Importante:** papel tipográfico fora do tamanho, filete ou barra fora do padrão, peso fora, HTML acima do limite, número de slides diferente.
- **Opcional:** o mesmo jeito de texto em tamanhos vizinhos (1 ou 2 px). Muitas vezes são papéis diferentes de propósito; só vira correção se for o mesmo papel.

## Prompt do revisor visual

Cole num subagente, trocando os caminhos:

```
Você é o revisor visual independente de um deck da VMB Invest. Você NÃO edita nada: só olha e classifica.

Leia primeiro o design system: <caminho do DESIGN.md>.
Depois olhe as fotos de cada slide (1920×1080, todos os passos abertos): <pasta>/01.png a <pasta>/NN.png.
As folhas de contato (folha-1.png...) servem para ver a sequência; os detalhes, confira na foto do slide.

Para cada problema, diga: o slide, o que está errado, a regra do DESIGN.md que ele fere e o nível:
- bloqueante: texto cortado, sobreposto, ilegível ou saindo do slide; rosto do palestrante cortado; foto proibida;
- importante: desvio do design system visível na tela (tamanho, cor, alinhamento, margem, filete, foto mal enquadrada);
- opcional: detalhe de acabamento.
Diga também o que está bem resolvido, em poucas linhas.

Não opine sobre o texto, a história nem a ordem dos slides: isso já foi aprovado pelo palestrante.
Ignore a barra de botões (HUD) e as notas do apresentador.
Não invente regra: se algo parecer estranho e não estiver no DESIGN.md, ponha como opcional e diga que não há regra.
Responda em português, numa lista curta por nível.
```

## Para usar em outro deck

Copie para a pasta do deck a régua que mais se parece com ele (`DESIGN - palestra com fotos.md` ou `DESIGN - decks de informação.md`), registre nela as decisões e exceções que o dono do deck aprovar e ajuste o bloco de regras do fim (nome, número de slides, cores e papéis). O `audita_ds.py` serve para qualquer deck feito com o `closerbase.py`.
