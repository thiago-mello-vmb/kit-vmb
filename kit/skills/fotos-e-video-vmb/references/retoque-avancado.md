# Retoque avançado de fotos de evento (método)

Para quando chegam dezenas ou centenas de fotos de um evento (jantar, palestra, premiação) e o pedido é "melhorar a imagem toda". Aprendido no retoque das fotos dos eventos da VMB, em novembro de 2026.

Este arquivo traz só o método. Os scripts originais dependem de listas de revisão feitas à mão foto a foto (arquivos JSON por evento) e não entram no kit. Para um evento novo, escreva os scripts a partir deste método, com as peças que o kit já tem: `visao.swift` (rostos, marcos dos olhos e boca, recorte de pessoas), `luz.py` (luz pela pele e balanço de branco) e `enquadrar.py` (recortes).

**Antes de começar, combine com quem pediu:** quantas fotos, para quando, se é "só um ajuste" ou "acabamento de álbum", e quem confere o resultado. Mostre uma amostra de 5 a 10 fotos antes de rodar o resto.

## A régua: "tudo normal"

- A pessoa tem que parecer ela mesma num dia bom. Sem pele plástica nem áspera, sem sobra de brilho no olho, sem mancha da correção.
- Não afinar, não mudar corpo, rosto nem expressão. Não abrir olho fechado.
- Não estender parede, não trocar teto, não inventar fundo. Usa-se só o que a foto tem.
- Salvar em JPEG de alta qualidade (95, 4:4:4). A versão para WhatsApp e redes sai sem EXIF (sem GPS).
- Conferir sempre em tamanho normal **e** com zoom no rosto.

## A ordem do pipeline

1. **Triagem** (antes de mexer em qualquer coisa)
   - Nitidez pela variância do Laplaciano (uma medida de quanto a imagem tem borda nítida): foto tremida sai da seleção.
   - Olhos abertos: abertura do contorno do olho (altura sobre largura), comparando cada pessoa com ela mesma nas outras fotos da série.
   - Fotos repetidas (mesma pose, segundos depois): ficar com a melhor de cada série. A nota é só ponto de partida: a expressão se decide olhando a folha com os rostos lado a lado. Prefira sorriso de boca fechada a boca aberta.
2. **Olho vermelho**
   - Mexe só na pupila, nunca na íris. Os marcos da pupila e do contorno do olho vêm do Apple Vision.
   - Tira o vermelho pelo método do "mixer de canais": o vermelho passa a ser a média do verde e do azul. Mantém textura e brilho.
   - Escurece a pupila de leve, como uma pupila real, e mantém o brilho de luz (o pontinho branco do flash).
   - A borda da pupila recebe a cor da íris da própria pessoa.
   - Também trata o brilho laranja ou dourado, comum em quem usa óculos.
   - Travas: não mexe em região escura, em mancha sem forma de pupila nem fora do contorno do olho.
   - **Revisão a olho é obrigatória.** Anote numa lista por foto: "olhos" falsos que o detector achou (nariz, armação, orelha) para excluir; brilhos que sobraram para retocar um a um; e, nos casos difíceis, um pincel de pupila (x, y, raio). **Nunca use raio maior que a pupila**: pincel grande pegou pele e manchou.
3. **Empilhamento** (só nas fotos escuras que têm uma "gêmea", mesma pose segundos depois)
   - Alinha a gêmea pixel a pixel e tira a média onde as duas concordam. O grão cai cerca de 40%, com informação real.
   - Onde a pessoa mexeu, fica só a foto base.
4. **Luz** (o `luz.py` do kit faz este passo)
   - Exposição pela pele: abaixo de L* 50 sobe em direção a 56; acima de 72 desce um pouco; no meio, não mexe.
   - Balanço de branco pelas camisas brancas, só metade da dominante, no máximo 4. Se as camisas não forem brancas, meça no que é branco fora das pessoas.
   - Sombras abertas sem clarear o preto do céu. A curva age numa camada-base e a textura volta por cima, para o branco não estourar.
   - Claridade leve (contraste de média escala), mais fraca no rosto.
5. **Pele**
   - Mesmo tom de pele entre as fotos do evento: metade do caminho até a mediana do evento, só no rosto e no pescoço.
   - Brilho de flash na pele reduzido pela metade, sem mexer em olhos, óculos, lábios e dentes.
   - Nas fotos muito clareadas, a pele fica áspera (nitidez, contraste local e grão somados). Correção: filtro guiado que separa a aspereza e devolve só 40% dela. **O pescoço entra junto**; sem ele, aparece a linha do queixo.
6. **Ruído**: forte no fundo escuro, moderado na pele. Em foto muito ruidosa, uma segunda passada em meia resolução para o grão grosso.
7. **Luz de cena** (só em foto com flash direto e parede clara logo atrás, a "cara de aniversário dos anos 90")
   - Recorte das pessoas pelo Apple Vision.
   - Escurece o fundo (de -0,5 a -1,1 EV conforme o brilho da parede), um pouco mais quente e com a cor contida, e põe uma vinheta suave. A pessoa não é tocada.
   - Conferir a borda do cabelo e do ombro no zoom. Não serve para foto de grupo com plantas atrás.
8. **Endireitar e recortar**
   - Medidor automático de inclinação erra com plantas, corpos e perspectiva. Decida com uma grade de linhas verticais, só por parede, coluna ou porta. Se as horizontais e as verticais discordarem, é perspectiva: gire só metade, ou não gire.
   - Para tirar um poste ou um objeto da borda, recorte **os dois lados** para o grupo continuar no centro. Cortar um lado só desloca as pessoas.
   - Se centralizar obrigar a cortar cabeça ou criança, só nivele e mantenha o quadro original.
9. **Tom do álbum** (opcional, quando pedirem "cara de ensaio")
   - Curva de filme suave (preto em L* 4,5, branco com ombro em L* 97,5), luzes um pouco douradas, verdes e azuis contidos com compensação na pele, grão fino só na luminância.
   - O tom é igual para o álbum inteiro: é isso que dá unidade. O grão usa semente fixa por foto, então o resultado se repete.
10. **Nitidez de saída**, só nas bordas.
11. **Entrega**
    - Selecionadas em resolução cheia.
    - Versão para WhatsApp e redes: lado maior 2048 px, nitidez de tela leve, cerca de 1 MB, **sem EXIF**.
    - Verticais 4:5 das fotos de uma pessoa só, centradas no rosto (`enquadrar.py`). Pule quem não cabe.
    - Ao copiar para a pasta compartilhada, confira cada arquivo por sha256 (uma "impressão digital" do arquivo) antes de apagar qualquer cópia.

## Folhas de conferência que ajudam

- Antes e depois, com zoom em cada rosto.
- Só os olhos, ampliados, para ver sobra de vermelho.
- Grade de verticais para decidir o giro.
- Versão atual e proposta de recorte lado a lado, com a linha de centro.
- O mesmo rosto em várias versões de pele, lado a lado.

## Cuidados com as pessoas

- Cliente em foto de evento só com autorização. Na dúvida, fica fora do recorte ou desfocado.
- Tela com dado, documento, crachá, placa de carro: cobrir com `cobrir_dados.py`.
- Foto de criança, uniforme ou nome de escola, fachada ou número de casa: fora do recorte ou coberto.
