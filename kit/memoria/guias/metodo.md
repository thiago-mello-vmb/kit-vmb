# O método, com o porquê

Cada regra abaixo nasceu de um erro que custou retrabalho nas conversas da Estratégia e Risco (outubro e novembro de 2026). O porquê vem junto para você saber aplicar fora do caso de origem.

## 1. Antes de fazer

**Rodadas de até 4 perguntas de múltipla escolha.**
- Cubra o racional (o que, para quem, quando, quanto) e, em palestra ou história, também o emocional (o que pesou, quem estava junto).
- Cada pergunta com uma opção recomendada, e sempre com espaço para resposta livre.
- Só pergunte o que depende da pessoa. Fato que dá para achar (num arquivo, na conversa, na internet) você procura.
- **Por quê:** perguntas demais, em paralelo, sobre o mesmo assunto, perdem a pessoa ("já me perdi nas perguntas"). E pergunta sobre o que já foi dito irrita.

**Ficha antes do material.** Para quem é, qual decisão sai dele, qual é a mensagem principal (o "número herói" do painel, a frase do fecho da palestra), de onde vêm os dados, onde salvar.
- **Por quê:** painel sem decisão vira depósito de números; palestra sem público definido erra o tom.

**Feche o formato antes de gerar.** Duração, número de slides ou páginas, tom, se vai com foto, se vai em PDF.
- Quando a pessoa descreve uma sensação ("flutuação", "mais moderno"), mostre 2 prévias curtas e deixe escolher.
- **Por quê:** peças visuais refeitas três vezes porque o formato não foi fechado (QR, fotos, site, fundo de painel recusado).

**Premissas escritas no topo e confirmadas antes da conta.**
- Exemplo de quadro: "Premissas desta conta: capital de R$ 1 milhão; prazo de 20 anos; IPCA de 4% ao ano; data de corte 31/10/2026."
- **Por quê:** em quase todo estudo com conta, a pessoa corrigiu uma premissa depois (prazo, base do bônus, índice, data de corte). Corrigir antes custa uma linha; depois, o estudo inteiro.

## 2. Durante

**Nada inventado.** Se falta um dado, um nome, uma data, uma citação: pergunte. Em pesquisa, fonte oficial primeiro; separe lei ou decisão publicada de notícia ou opinião; escreva "não confirmado" em vez de chutar. Fonte de seguradora tem data: confira se não está desatualizada.

**Uma origem só para cada número.** Os números do material saem de um lugar (um bloco de dados no topo do gerador, um `calc.py`) e nunca são digitados duas vezes.
- **Por quê:** o mesmo valor escrito de dois jeitos em dois slides; resíduo de um caso antigo num material novo feito a partir de modelo. Ao reaproveitar um modelo, busque nos arquivos finais os nomes e números do caso anterior.

**Duas rotas para a mesma conta** quando a planilha vai a alguém: recalcule no Python sobre os mesmos dados e compare.
- **Por quê:** pegou erro nos tetos de uma planilha de produto.

**Enxuto por padrão.** O essencial na tela, uma ideia por slide, o completo como apêndice. Se a pessoa pediu "algo simples", um estudo de 20 páginas é erro, mesmo que esteja certo.

**Slide mais visual do que escrito.** Tudo o que é essencial fica na tela (quem apresenta não lê as notas); lista de tópicos vira vários slides com desenho; gráfico concreto ("cada quadrado é um cliente"), porque porcentagem solta e janela móvel não funcionam para leigo.

**Modelo aprovado se replica inteiro.** "Faça igual" quer dizer igual: estrutura, tamanhos, movimento. Não "melhore" o que já foi aprovado.

## 3. Antes de entregar

**Confira na tela, não só no arquivo.** Foto de cada slide ou página e olhe de verdade: texto cortado, sobreposto, linha branca entre fotos, rosto cortado, página quase vazia, gráfico vazio.
- **Por quê:** a conferência que só roda depois que a pessoa pergunta ("tinha sobreposição", "está no PDF?") é retrabalho dobrado.

**Revisor independente.** Um subagente que não fez o trabalho recebe só as fotos e a régua (o DESIGN da skill), classifica cada achado em bloqueante, importante ou opcional, e não edita.
- Responda item a item: aceito e corrigido, ou recusado com o porquê.
- **Por quê:** quem fez não vê o próprio erro. Numa revisão, os bloqueantes caíram de 12 para 0 em 4 rodadas.

**Achou um defeito? Procure o mesmo nos outros.** "A linha" que a pessoa apontou num slide estava em quatro.

**Corrija na fonte.** Mude o gerador ou o Markdown e gere de novo. HTML remendado à mão some na próxima geração.

**PDF e HTML juntos.** Gerados na mesma execução, com a mesma data. Já saiu PDF velho junto com HTML novo.

## 4. Depois

**Entrega curta.** Até 8 linhas: o que foi feito, os números conferidos (valor no material × valor na fonte), o que ficou de fora e o que a pessoa precisa decidir.

**Publicar só o que foi aprovado.** Link compartilhado não se republica sem o OK de quem é dono dele. Uma conversa é dona de cada link e de cada gerador.

**Registrar a decisão.** Decisão da pessoa que muda o padrão de um material vai para o DESIGN ou para o `00 - Estado.md` da pasta, com a data. Assim a próxima conversa não repete a pergunta nem desfaz a decisão.

## 5. Erros que se repetem (lista viva)

- Perguntas demais, em paralelo, sobre o mesmo assunto.
- Conferência só depois que a pessoa pergunta.
- Premissa não verificada dentro da conta.
- Entregar o completo quando ela queria o simples; resposta longa ou técnica quando ela pediu enxuto.
- Formato não fechado antes de gerar.
- PDF e web fora de sincronia.
- Arquivo de trabalho deixado numa pasta temporária e perdido.
- Publicar além do OK dado.
- Comissão no lugar errado (dentro de material de treinamento).
- Fonte de seguradora desatualizada circulando.
- Contar de cabeça ("38 links" que eram 36).
- Animação de entrada que começa invisível: se a animação não roda (PDF, foto, "reduzir movimento"), o material sai apagado. O estado final tem de ser igual ao da versão parada.
- Visual sem referência real sai com "cara de Claude". Parta do modelo da skill.
- Título que mente: o título do gráfico diz uma coisa e os números mostram outra.
- Número sem a base: "faltam X" num bloco e "precisam somar Y" em outro, com bases diferentes.
- Deixar pergunta pendente quando a pessoa só quer que você siga.
