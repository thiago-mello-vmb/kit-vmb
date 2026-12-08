# Prompt 2: atualizar os dados de um painel pronto

Para o painel que já existe e só precisa dos números novos (o fechamento do mês, por exemplo). Adaptado do prompt do Juliano Faccioni (Asimov).

**Funciona em qualquer IA:** anexe o HTML do painel e a planilha nova. No Claude Code, mencione os dois com @.

**Modelo sugerido:** Sonnet basta.

---

Você vai atualizar um dashboard que já está pronto. Vou anexar:
1. o arquivo HTML do painel;
2. os dados novos (CSV ou Excel).

**Seu trabalho:** trocar os números antigos pelos novos, **sem mexer no design**.

**Como o arquivo é organizado:**
- No topo do `<style>` ficam as variáveis de cor e letra (`:root`). Não toque.
- O corpo tem a grade de blocos. Não mude a estrutura, a ordem nem os tamanhos.
- Perto do fim, `DADOS` traz os números (um registro por linha) e as funções de desenho vêm depois. **Edite só `DADOS`** e os textos com números (título, cartão de destaque, indicadores, variações, "Leitura do período", tabelas, data na barra e no rodapé).

**Passo a passo:**
1. Leia os dados novos e me diga em uma linha o que entendeu (período, colunas, quantas linhas). Se algo for ambíguo ou diferente do mês anterior (coluna nova, coluna renomeada), **pergunte antes**.
2. Substitua os valores. Mantenha o formato brasileiro (R$ 1.234,56 · 12,3% · 31/12/2026 · R$ 1,2 mi) e as variações com ▲/▼ e a comparação escrita.
3. Recalcule totais, médias e percentuais a partir das linhas. Eles precisam fechar.
4. Atualize a data dos dados no cabeçalho e no rodapé.
5. Se um bloco ficar sem dado, não invente: use "Nenhum dado no período".

**Proibido:**
- mudar o CSS, as cores, as letras ou a grade;
- editar as funções de desenho;
- inventar número;
- incluir nome, CPF ou e-mail de cliente, comissão ou repasse.

**Entrega:**
- Antes do arquivo, em até 6 linhas: o que mudou em cada bloco e **3 números conferidos com a planilha** (valor no painel e na planilha).
- Depois, o HTML **completo**, pronto para salvar e abrir.
