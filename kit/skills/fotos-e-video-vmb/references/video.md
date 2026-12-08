# Vídeo curto (Reels e Stories): detalhes

Complemento da seção 6 do `SKILL.md`. Aprendido na edição de vídeos para as redes da VMB, em novembro de 2026.

## 1. O diagnóstico, item por item

Leia o `analise/relatorio.md`, as folhas de contato (`folha_01.jpg`...) e a transcrição. Aponte cada problema com o tempo (`00:12`) e a correção proposta, nesta ordem:

1. **Começo.** Os 3 primeiros segundos seguram quem está rolando a tela? Nada de "oi, pessoal", "bom dia", respiração ou ajeitar o celular antes da primeira frase. Se o gancho (a frase que prende) está no meio, proponha trazê-lo para o começo.
2. **Cortes.** Silêncios longos, frase repetida, tomada errada, "é...", "né", e o final que se arrasta depois da última frase forte. O ponto de corte sai do **silêncio medido**, não do tempo da palavra (a transcrição erra até 1 s perto das pausas).
3. **Enquadramento.** Rosto de quem fala em destaque, olhos perto do terço de cima, sem cabeça cortada nem espaço morto. No 9:16, um enquadramento por trecho, na posição que o relatório mede. Se a pessoa mal aparece, diga que regravar sai melhor.
4. **Luz.** Rosto escuro, fundo estourado, contraluz, cor amarelada ou azulada. Correção leve: "tudo normal", sem filtro.
5. **Áudio.** Volume, chiado, eco, barulho de fundo. O padrão é −14 LUFS (LUFS é a medida de volume percebido que as redes usam).
6. **Legenda.** Quase todo mundo assiste sem som: sugira legenda quase sempre. Blocos curtos (até umas 5 palavras), branca com contorno, fora da área dos botões. Nome próprio, sigla e número: conferir um a um.
7. **Texto na tela.** Um título curto nos primeiros segundos, quando ajudar o gancho. Dentro da área segura e **nunca em cima do rosto**.
8. **Duração.** O vídeo acaba quando a mensagem acaba. Reels: avise acima de 90 s. Stories: até 60 s por parte.
9. **Capa e nitidez.** O relatório aponta trecho tremido e sugere três quadros para a capa (os de rosto mais nítido). Escolha olhando boca e olhos.
10. **Regras.** Tela com dado (cobrir), cliente (cortar da fala e da imagem), comissão (nunca), uso de IA (declarar).

## 2. Formatos e áreas seguras

| | Reels | Stories |
|---|---|---|
| Tamanho | 1080 × 1920 (9:16) | 1080 × 1920 (9:16) |
| Duração | o que o conteúdo pedir; avise acima de 90 s | até 60 s por parte; mais longo vira sequência |
| Sem texto | ~250 px em cima, ~420 px embaixo e a faixa da direita (curtir, comentar, enviar) | ~250 px em cima e ~250 px embaixo |
| Capa | o perfil mostra o **meio** em 3:4: rosto no centro | não tem |
| Arquivo | MP4 H.264, 30 fps, áudio AAC 48 kHz, −14 LUFS | igual |

Os números das áreas vêm de guias de mercado e divergem entre si. Use as margens mais folgadas. O `video_editar.py` também aceita `"formato": "4:5"`, `"1:1"` e `"original"`.

## 3. O `plano.json`

Modelo em `exemplo/plano-exemplo.json`. Caminhos relativos à pasta do plano.

| Campo | O que é |
|---|---|
| `entrada`, `saida` | o original (em `bruto/`) e a versão nova (`editado/v1-reels.mp4`, depois v2, v3...) |
| `formato` | `9:16`, `4:5`, `1:1` ou `original` |
| `trechos` | o que **fica**, no tempo do original: `{"de", "ate"}`. Com `x`, `y` e `zoom` próprios, vira "corte com zoom" (10 a 15% na frase forte) |
| `enquadramento` | centro do recorte (0 a 1) e zoom padrão de todos os trechos. Use o centro do rosto que o relatório mede |
| `luz` | `brilho` (−0,1 a 0,1), `contraste`, `saturacao`, `gama` (1,0 = sem mudança). Mexa pouco |
| `audio` | `lufs` (−14), `passa_alta` (80 Hz tira o ronco grave), `tirar_chiado` (redução de ruído leve) |
| `sons` | "pop" baixinho na entrada de cada gráfico. `false` para vídeo sério |
| `legenda` | `srt` aprovado, `y` (0,775), `tam` (66), `destaques` (palavras em ciano), `caixa` (fundo marinho) |
| `textos` | títulos e frases: `texto`, `de`, `ate`, `y`, `tam`, `caixa`, `anim`, `destaques` |
| `graficos` | efeitos animados (tabela abaixo) |
| `borrar` | `x`, `y`, `w`, `h` (0 a 1) do **original**, `de` e `ate` do original. Mosaico grosso com desfoque |
| `fps` | 30 |
| `capa` | tempo, no vídeo final, do quadro que vira `_capa.jpg` |

### Os gráficos (`video_graficos.py`)

Desenhados com Pillow no próprio Mac, sem IA, então não precisam do rótulo de IA. Ciano como único destaque, cartões no marinho, cantos retos e ícones de traço.

| `tipo` | Campos | Para quê |
|---|---|---|
| `numero` | `valor`, `de_valor`, `prefixo`, `sufixo`, `rotulo`, `y`, `conta` (s), `casas` | número que conta até o valor |
| `lista` | `itens`, `tempos` ou `intervalo`, `y`, `marcador` (`check`, `x`, `alerta`) | sinais, erros, passos, item a item |
| `icone` | `nome`, `rotulo`, `x`, `y`, `tam` | reforçar uma ideia |
| `imagem` | `arquivo`, `modo` (`cartao` ou `cheia`), `x`, `y`, `largura`, `proporcao`, `foco` | foto em cartão ou em tela cheia |
| `atras` | `texto`, `y`, `tam`, `cor` | palavra grande **atrás** da pessoa (precisa do recorte do Apple Vision) |
| `texto` | ver `textos` | título ou frase |

- Ícones: escudo, coracao, casa, familia, pessoa, check, x, alerta, relogio, dinheiro, saude, calendario, guarda_chuva, crescimento. Folha com todos: `"$PY" "$S/video_graficos.py" icones.jpg`.
- Animações (`anim`): `pop`, `subir`, `deslizar`, `fade`, `nenhuma`. Tudo entra em 0,35 s.
- Letra: Montserrat, se estiver instalada no Mac (arquivos `Montserrat-Bold.ttf` e `Montserrat-SemiBold.ttf` em `~/Library/Fonts`); se não, Avenir Next, que já vem no macOS. Instalar a fonte é decisão de quem pediu.

## 4. Revisor independente (antes de entregar)

Chame outro agente que **só vê os quadros de conferência** (`editado/v1-reels_conferencia/`) e estas regras, sem o seu raciocínio. Prompt:

> Você revisa quadros de um vídeo curto para Instagram (1080 × 1920). Olhe cada imagem desta pasta: [caminho]. Aponte só o que bloqueia a entrega, com o nome do arquivo: (1) texto, legenda ou gráfico em cima do rosto de quem fala; (2) texto cortado, saindo da tela ou nas faixas que o Instagram cobre (~250 px no alto, ~420 px embaixo, a faixa da direita); (3) tela, papel ou celular com número, nome ou e-mail legível; (4) erro de português ou de nome na legenda; (5) rosto de outra pessoa que não deveria aparecer. Se não houver nada, responda "nada bloqueia". Não sugira melhorias de estilo.

Corrija no `plano.json` até o revisor responder "nada bloqueia". Depois disso, quem decide se ficou bom é a pessoa, assistindo **no celular**.

## 5. O que dá e o que não dá

**Dá:** cortar, emendar, tirar silêncio e tomada errada, mudar a ordem (gancho para o começo), reenquadrar para 9:16 seguindo o rosto, corte com zoom, luz e cor leves, volume em −14 LUFS, chiado leve, legenda com palavras em destaque, título, número que conta, lista, ícone, foto em cartão, texto atrás da pessoa, capa, divisão em partes para Stories, mosaico em tela com dado.

**Não dá (diga com franqueza):**
- Assistir como gente: o Claude lê quadros soltos e o texto da fala. Não vê o movimento entre um quadro e outro, nem expressão fina, ritmo, tom de voz ou música. O "ficou bom?" final é da pessoa.
- Acertar sempre a transcrição: nome, sigla e número podem sair errados. A legenda passa pela pessoa antes de ser queimada.
- Salvar áudio muito ruim (vento, eco forte, voz abafada), foco perdido, tremido forte ou rosto fora do quadro: regravar sai melhor.
- Cobrir uma tela que está colada atrás da cabeça no vídeo sem cobrir a pessoa: o mosaico do vídeo é um retângulo. Reenquadre para a tela sair do quadro ou regrave.
- Pôr música: a música licenciada a pessoa escolhe no próprio Instagram.
- Publicar, agendar ou responder comentário.
- Gerar vídeo ou imagem com IA aqui dentro, ou animação de cinema (3D, objeto que segue a mão).

## 6. Efeitos mais elaborados (opcional)

O HyperFrames (código aberto, licença Apache 2.0) escreve efeitos em HTML e anima com GSAP: vidro com desfoque, holofote, listas com mola, gráfico animado. O acabamento é melhor que o do `video_graficos.py`, mas leva cerca de 2,3 vezes mais tempo e **pede instalação com `npm`**, que baixa pacotes da internet.

- Só instale com o OK de quem pediu. O kit não instala.
- Se usar: o `video_editar.py` faz a base limpa (recorte, mosaico, luz, áudio) e o HyperFrames põe os efeitos por cima. Desligue a telemetria (`HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`), use o Chrome instalado e passe o volume para −14 LUFS no fim (ele entrega perto de −11).

## 7. Lições que ficaram

- **Nomes e siglas:** a transcrição escreveu "Ikatu" e "Mag". O `glossario.json` troca sozinho. Todo erro novo de empresa, produto ou sigla entra no glossário (nunca nome de cliente).
- **Números falados:** "duzentos mil" saiu como lixo na transcrição. Número na legenda: conferir sempre; vale pôr o valor também num gráfico.
- **Borrão leve deixa ler.** Tela com dado leva mosaico grosso com desfoque.
- **Título no alto caiu em cima do rosto** e quebrou com uma palavra sozinha. A quebra agora é equilibrada e o `video_editar.py` avisa quando texto cobre o rosto.
- **Legenda no queixo:** em 0,745 da altura encostou no queixo. Use ~0,775 e confira de novo nos trechos com zoom.
- **Texto atrás da pessoa:** com o texto todo acima da cabeça, o efeito some; com a cabeça no meio das letras, a palavra fica ilegível. A cabeça deve cobrir só o pé das letras do meio. Palavra comprida vai em duas linhas, a de baixo maior.
- **Espaço para gráfico:** com o rosto no meio do quadro, sobra pouco espaço acima da cabeça. Na gravação, peça um palmo de espaço acima da cabeça.
- **HDR do iPhone:** sem conversão, o vídeo fica lavado ou estourado no Instagram. O kit converte com o `avconvert` da Apple, que já vem no macOS.
- **Formato não fechado** foi o erro que mais deu retrabalho. Feche Reels ou Stories, duração, tom e legenda antes do plano.
- **Velocidade:** um vídeo de 20 s com legenda e cinco gráficos leva uns 20 s para editar. Um Reels de 60 a 90 s, 1 a 2 minutos.
