# Vídeo e imagem: o padrão VMB e as lições

Memória para o Claude de quem trabalha na VMB Invest e vai tratar foto, montar post ou editar vídeo curto (Reels, Stories, depoimento e convite de evento). Cada regra nasceu de uma versão reprovada na Estratégia e Risco entre novembro e dezembro de 2026; o porquê vem junto.

Peça que vai para rede social passa antes pelo manual de compliance (arquivo 04). Dado de cliente nunca aparece. Quem publica é a pessoa, nunca o Claude.

---

## 1. Foto

**O princípio: a foto real, com o mínimo necessário.** O que estragou fotos aqui foi retocar demais, não de menos.

- **Foto de celular moderno (iPhone recente): o original, com só o obrigatório.** Obrigatório é tirar olho vermelho de flash e cobrir tela com dado. Cor, luz, contraste, grão ou "cara de fotógrafo" só depois de mostrar 2 ou 3 fotos de prévia e ter o OK. Um lote inteiro com acabamento "profissional" foi reprovado assim: "o original está melhor que o seu".
- **Retoque "tudo normal":** sem sobra de brilho no olho, sem mancha da correção, sem pele plástica e sem pele áspera (as duas foram reprovadas). Nada de afinar, mudar corpo, rosto ou expressão.
- **Nunca inventar fundo:** não estender parede, chão ou teto para caber num formato. Foto deitada de grupo vai na horizontal ou no quadrado; onde o formato pede vertical, vira **cartão**: a foto inteira emoldurada sobre o marinho da VMB (`#111A21`).
- **Recorte pelos dois lados:** ao tirar algo da borda (um poste), corte os dois lados, para quem está na foto continuar no centro. Se centralizar corta cabeça, não corte.
- **Rosto em destaque:** olhos perto do terço de cima; nunca foto em que a pessoa mal aparece ou de máscara. Na escolha, prefira sorriso de boca fechada e todos de olhos abertos.
- **Mosaico (cobrir dado):** só em notebook, monitor ou tablet com dado, e em papel com dado ou QR. Tela de celular ao longe não precisa. **Telão e slide de palestra não levam mosaico:** são o conteúdo do evento, não dado. Mosaico forte, nunca borrão leve, e conferido com zoom.
- **Endireitar** só quando pedirem, e a olho, pela parede ou coluna: o automático já girou foto certa.
- **Entrega enxuta:** uma foto final por item, em resolução cheia, que serve para Instagram e LinkedIn. Formatos extras e artes só quando pedirem.
- **Sempre sem os dados da foto** (GPS e aparelho) no arquivo final.

**Formatos:**

| Uso | Tamanho | Cuidado |
|---|---|---|
| Feed | 4:5, 1080 × 1350 | A grade do perfil mostra 3:4: rosto e título no miolo |
| Quadrado | 1:1, 1080 × 1080 | |
| Stories e capa de Reels | 9:16, 1080 × 1920 | O app cobre uns 250 px em cima, 420 a 450 px embaixo e 130 px à direita |
| Slide | 16:9 | Rosto do palestrante sempre à vista |

**Arte com texto:** título em Montserrat 800, branco, sobre a foto escurecida; rótulo pequeno em ciano `#12B6D3`; pouco texto. Logo conforme a pasta `Logos/` (com a XP quando é VMB Invest; Corretora quando é seguro).

---

## 2. Vídeo curto

### O fluxo

1. **O original da câmera** (o que passou pelo WhatsApp chega comprimido). O original nunca é alterado: trabalhe numa cópia.
2. **Ler o vídeo:** quadros (`ffmpeg -i video.mp4 -vf fps=1 quadros/%03d.jpg`) e a fala transcrita.
3. **Fechar o formato** com quem pediu: Reels ou Stories, duração, tom, legenda.
4. **Diagnóstico com tempo** (`00:12`): começo que segura nos 3 primeiros segundos; rosto em destaque; luz; áudio; legenda; texto fora das áreas cobertas e nunca em cima do rosto; tela com dado coberta.
5. **Plano aprovado antes de editar.** A pessoa confere o texto da legenda antes de ele ser gravado no vídeo.
6. **Editar, conferir os quadros, entregar.** Quem publica é a pessoa.

### Corte: sem picotar

- **Mínimo de cortes.** Fala contínua fica contínua. Tire só o tropeço que a pessoa apontar; cortar frase "deixa sem mensagem adequada", e quem assiste é gente, não robô.
- Várias emendas viraram "colcha de retalho". Se tirar um trecho cria mais um salto, deixe o trecho. Se precisar emendar, **cubra a emenda com imagem de apoio**, nunca com fusão no rosto.
- **Enquadramento fixo.** Nada de zoom alternado no meio da fala ("muito picotado"). Zoom leve só depois de um corte de verdade, para disfarçar o salto.
- Estalo de boca: abaixe o volume dele, não corte.

### Imagem de apoio (B-roll)

- **Só vídeo de verdade.** Foto "passando" (zoom ou panorâmica numa foto parada) foi reprovada: parece slideshow.
- Menos e mais longa: uns 3 segundos cada, estável (panorâmica tremida sai), câmera lenta suave de 75%, quadro centrado em quem está ali.
- O áudio continua sendo só a voz de quem fala; a imagem de apoio entra sem o som dela.
- Nunca cabeça de convidado cortando o quadro, nem alguém do time se arrumando ("não vende o evento").
- Faltou vídeo de gente? Use detalhe do evento (mesa, palco, material) e peça tomadas novas. Nunca preencha com foto.

### Áudio

- **Na dúvida, o som natural.** Redução de ruído comum (`afftdn`, `anlmdn`) e compressor em salão cheio deixaram a voz "dentro de um aquário" e foram reprovados.
- Para destacar a voz num ambiente com conversa: separar a voz com um programa de IA feito para isso (o DeepFilterNet, gratuito, instalado só com o OK da pessoa), **com pouca força**. Forte demais deixou a voz "robotizada". O que foi aprovado: um canal só do iPhone (a soma em mono abafa), separação leve (−15 dB), equalização leve (corta abaixo de 80 Hz, −2 dB em 300 Hz, +1,5 dB em 3 kHz), sem reforço de agudo e sem de-esser.
- Outra saída, sem programa: a **"Mixagem de áudio" do próprio iPhone** (Fotos › Editar), antes de mandar o vídeo.
- **Sempre mande o antes e depois para a pessoa ouvir.** Não decida pelo número de dB.
- Volume final padrão do Reels: −14 LUFS.

### O modelo do vídeo de evento (depoimento e convite)

Aprovado depois de 20 versões:
1. **Capa inicial** só com o nome do evento e os logos num bloco enquadrado e proporcional: VMB Invest e XP Investimentos no mesmo tamanho, na mesma linha; "PATROCÍNIO" entre dois fios da mesma largura; o logo do patrocinador com a letra na altura das maiúsculas da VMB (só a marca, com a autorização dele).
2. **A fala**, com o título do evento fixo no alto (sem interrogação solta: "MÉDICO?" ficou feio) e legenda em Montserrat 800, branca, com a palavra-chave em azul.
3. **Imagens do evento** (só vídeo, em câmera lenta), cobrindo as emendas.
4. **Fecho:** "Participe do próximo", e a capa final "Quer ser convidado para o próximo?" com "**Comente aqui** que vamos entrar em contato."

### Comandos úteis (ffmpeg)

```bash
ffmpeg -i in.mp4 -ss 00:00:03 -to 00:00:41 -c copy trecho.mp4                         # cortar
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy vertical.mp4        # 9:16 (ajuste o x do crop para o rosto)
ffmpeg -i in.mp4 -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" -c:v copy som.mp4 # volume do Reels
ffmpeg -i in.mp4 -af "pan=mono|c0=c0" -c:v copy um-canal.mp4                         # um canal só do iPhone (c0 = esquerdo)
ffmpeg -i in.mp4 -vf "setpts=PTS/0.75" -an lento.mp4                                  # câmera lenta de 75% (apoio, sem som)
```

- Vídeo de iPhone em **HDR** precisa virar SDR antes (no Mac: `avconvert`, ou exportar pelo app Fotos), senão fica lavado no Instagram.
- Saída: MP4 H.264, 30 fps, áudio AAC 48 kHz.
- Legenda: blocos curtos (até umas 5 palavras), branca com contorno, fora da área dos botões. Nome próprio e termo técnico (Icatu, DIT, PGBL, VGBL) conferidos um a um.
- Para texto animado com acabamento melhor, o HyperFrames (código aberto da HeyGen) faz a camada de efeitos por cima do vídeo limpo. Só instale com o OK da pessoa.

### Antes de entregar

- [ ] Rosto à vista e sem texto por cima; nada cortado fora da área segura.
- [ ] Legenda conferida palavra a palavra; nomes certos.
- [ ] Áudio ouvido com o antes e depois; nada de "aquário" ou voz robótica.
- [ ] Tela com dado coberta; pessoa que aparece autorizou; música licenciada.
- [ ] Peça de rede social revisada com o manual de compliance (arquivo 04).
- [ ] Se puder, um revisor independente (outro Claude que só vê os quadros de conferência) aponta o que bloqueia.
