---
name: fotos-e-video-vmb
description: Trata prints, fotos e vídeos curtos no padrão da VMB Invest. Cobre dados em print ou foto de tela com mosaico forte e confere, lendo o texto de novo, que nada ficou legível; enquadra a foto no rosto nos formatos 4:5, 1:1, 9:16 e 16:9, acerta a luz de leve ("tudo normal") e entrega sem GPS; edita vídeo para Reels e Stories (cortes, legenda, títulos, gráficos animados, −14 LUFS). Use quando a pessoa pedir "borra esse print", "esconde os dados dessa tela", "tira o nome do cliente da imagem", "põe esse print no slide", "recorta essa foto para o Instagram", "deixa no 4:5", "foto para a minha apresentação", "melhora a luz dessa foto", "edita esse vídeo para Reels", "põe legenda no vídeo", "corta os silêncios", ou mandar um print, uma foto ou um vídeo para tratar. Não use para montar a apresentação (skill apresentacao-padrao-vmb), o painel (painel-padrao-vmb) ou a análise de números (analise-de-dados-vmb), nem para gerar imagem ou vídeo com IA.
---

# Fotos, prints e vídeo no padrão VMB

Método e ferramentas aprendidos nos eventos e nas redes da VMB e aprovados na Estratégia e Risco da VMB, em novembro de 2026. O que mais se usa no dia a dia é a seção 4: **cobrir dados num print** antes de pôr num slide, num e-mail ou num post.

## 1. Quando usar o quê

| Pedido | O que fazer | Ferramenta |
|---|---|---|
| Print de sistema, planilha, e-mail ou WhatsApp para slide, documento ou post | Cobrir os dados e conferir | `cobrir_dados.py` (seção 4) |
| Foto com tela, papel ou crachá aparecendo | Cobrir a área, sem passar por cima da pessoa | `cobrir_dados.py --proteger-pessoa` |
| Foto do palestrante ou da equipe para slide | Enquadrar no rosto (16:9 ou o formato do slide) | `enquadrar.py` (seção 5) |
| Post de feed, Stories, capa de Reels | Formatos 4:5, 1:1, 9:16, conferir as áreas que o Instagram cobre | `enquadrar.py` |
| "A foto está escura", "está amarelada" | Ajuste leve de luz e branco | `luz.py` |
| Vídeo para Reels ou Stories | Fluxo de vídeo (seção 6) | `video_analisar.py`, `video_editar.py` |
| Dezenas de fotos de um evento, "acabamento de álbum" | Pipeline avançado (olho vermelho, empilhamento, pele, tom) | método em `references/retoque-avancado.md` |

Antes de gerar, **feche o formato com quem pediu**: para onde vai (slide, feed, Stories, WhatsApp), quais tamanhos, se quer só a foto ou a foto com arte. Formato não fechado foi o erro que mais deu retrabalho. Sem combinado, entregue uma versão final por item, e os formatos extras só se pedirem.

## 2. Requisitos e como rodar

- **Mac.** A leitura de texto, os rostos e o recorte de pessoas usam o Apple Vision (já vem no macOS). Na primeira vez, os scripts compilam `visao.swift` sozinhos (precisa das ferramentas de linha de comando da Apple: `xcode-select --install`, com o OK da pessoa). O binário fica em `~/.cache/kit-vmb/bin`.
- **Transcrição de vídeo:** reconhecedor de fala do **macOS 26** ou mais novo (`fala.swift`), no próprio Mac, sem internet. Em macOS mais antigo, o resto funciona e a legenda é escrita à mão.
- **Vídeo:** ffmpeg do Homebrew (`brew install ffmpeg`, só com o OK da pessoa). Foto e print não precisam dele.
- **Python do kit:** Pillow, NumPy e OpenCV.

```bash
PY="${PY:-$HOME/.venvs/kit-vmb/bin/python}"; [ -x "$PY" ] || PY=python3
S=~/.claude/skills/fotos-e-video-vmb/scripts
"$PY" "$S/teste.py" /tmp/teste-fotos-video     # teste: tela, foto e vídeo fictícios, ~15 s (mais a compilação na 1ª vez)
"$PY" "$S/teste.py" /tmp/teste-fotos --sem-video
```

O teste termina em "TUDO OK" ou lista o que falhou. Ele prova, entre outras coisas, que um mosaico fraco de propósito é **reprovado** pela conferência.

## 3. Regras que valem para tudo

- **O original nunca é alterado.** Toda saída é um arquivo novo; os scripts se recusam a gravar por cima da entrada. No vídeo, cada entrega é uma versão (v1, v2...).
- **Quem publica, envia ou posta é a pessoa.** Você entrega o arquivo.
- **Nenhum dado de cliente** na imagem final: nome, CPF, telefone, e-mail, valor, apólice. Cliente em foto de evento só com autorização dele; na dúvida, fica fora do recorte ou coberto.
- **Comissão nunca aparece**, nem em número nem em pista.
- **Tela de sistema da VMB (Sistema VMB, Hub de Plano de Saúde e Seguros PJ), planilha, e-mail, WhatsApp ou celular: sempre cobrir.** Na dúvida, cubra.
- **Sem GPS:** tudo sai sem EXIF (os dados da foto: localização, aparelho, data). Os scripts conferem.
- **Nada inventado:** não estender parede, não trocar teto, não preencher fundo, não apagar pessoa "como se não existisse". Só o que a foto tem. Formato que a foto não preenche vira cartão (a foto inteira sobre o marinho).
- **Mudança grande pergunta antes:** tirar pessoa, mudar a cena pelo recorte, trocar a foto escolhida.
- **IA declarada:** se alguma imagem ou vídeo for gerado por IA, a legenda do post diz e o rótulo de IA do Instagram é marcado. Retoque, corte, legenda e os gráficos deste kit não são IA.
- **Conferir na tela:** olhe cada resultado com a ferramenta de leitura de imagem, em tamanho normal e com zoom no rosto e nas áreas cobertas. Não entregue sem ter olhado.

## 4. Prints e telas com dado

**Por quê:** borrão leve deixa ler. Um desfoque comum, de poucos pixels, deixou CPF e valores legíveis no teste do kit. O padrão é **mosaico forte** (quadrados grandes, nunca menores que a letra, mais um desfoque leve) ou **tarja**. E a conferência é por leitura de texto (OCR): o Mac tenta ler de novo a imagem coberta.

### O passo a passo

1. **Veja o que o Mac lê** e onde (coordenadas em pixels):
   ```bash
   "$PY" "$S/cobrir_dados.py" --ler print.png
   ```
   Use essa lista só para decidir as áreas. Não copie o que foi lido para nenhum material.
2. **Escolha o modo:**
   - `--auto numeros`: cobre toda linha com algarismo (valor, CPF, telefone, data, apólice). Bom para print em que os nomes podem ficar (raro).
   - `--auto tudo --manter "Nome|Status|Prêmio"`: cobre todo texto e deixa à mostra só os títulos de coluna que forem **exatamente** esse texto. A leitura do Mac às vezes tira o acento ("Prêmio" vira "Premio"): se um título com acento sair coberto, escreva as duas formas (`"Prêmio|Premio"`). É o modo mais seguro para tela de sistema com cliente: o slide mostra a estrutura da tela sem nenhum dado.
   - `--padrao "Maria|Silva|@"`: cobre as linhas que contêm esse texto (nome, e-mail).
   - `--regiao X0,Y0,X1,Y1` (pixels ou %, ex.: `5%,40%,95%,70%`): retângulo fixo. Use para tabela inteira, gráfico com valores, celular, foto de documento, e sempre que o Mac não ler o texto (tela fotografada fora de foco).
   - Dá para juntar modos no mesmo comando.
3. **Cubra e confira** (a conferência é automática):
   ```bash
   "$PY" "$S/cobrir_dados.py" print.png print_coberto.png --auto tudo --manter "Cliente|CPF|Status" --folha folha.jpg
   "$PY" "$S/cobrir_dados.py" foto.jpg foto_coberta.jpg --regiao 45%,40%,78%,72% --proteger-pessoa --folha folha.jpg
   ```
   - "Conferência OK" = o Mac não leu nada nas áreas cobertas e nenhum número que devia sumir aparece em outro lugar.
   - "CONFERÊNCIA FALHOU" (código 3) = aumente `--margem` ou `--bloco`, ou use `--estilo tarja`, e rode de novo.
   - `--proteger-pessoa`: numa foto, o mosaico não passa por cima de quem está nela (tela atrás da cabeça). Confira a borda do cabelo.
4. **Olhe a folha** (`--folha`): áreas cobertas em ciano, o que sobrou legível em vermelho. Depois olhe a imagem final com zoom. **A leitura do Mac é uma conferência, não uma prova:** no teste, ela deixou de ler dois telefones que um olho humano ainda lia no borrão fraco. Quem garante é o bloco grande (automático) e o seu olhar.
5. **Entregue** a imagem coberta. A folha de conferência é só para você.

### Dicas

- Print vai para slide: cubra antes de recortar ou redimensionar, para o mosaico acompanhar a escala.
- Tela fotografada (monitor, celular na mesa): cubra **a tela inteira** por região, mesmo que o Mac não leia nada. Fora de foco ainda pode dar para ler um número grande.
- Mosaico ou tarja? Mosaico mostra que algo foi escondido de propósito e mantém a cara da tela. Tarja (`--estilo tarja`, cor `#DCE3E8` da marca) é mais limpa num slide de processo.
- Nunca use desfoque leve do editor de imagens nem marca-texto preto semitransparente.

## 5. Foto para material e redes

### Enquadrar

```bash
"$PY" "$S/enquadrar.py" foto.jpg saida/ --so 4x5,1x1,9x16
"$PY" "$S/enquadrar.py" foto.jpg saida/ --so 16x9 --rosto 1      # outro rosto (a lista sai na tela)
"$PY" "$S/enquadrar.py" grupo.jpg saida/ --grupo --so 4x5,3x2
"$PY" "$S/enquadrar.py" foto.jpg saida/ --aparar 120             # tira 120 px dos DOIS lados
```

| Formato | Tamanho | Uso |
|---|---|---|
| 4x5 | 1080 × 1350 | feed (o principal) |
| 1x1 | 1080 × 1080 | feed quadrado |
| 9x16 | 1080 × 1920 | Stories, Reels, capa de Reels |
| 3x4 | 1080 × 1440 | como a grade do perfil mostra |
| 3x2 | 1200 × 800 | LinkedIn na horizontal |
| 16x9 | 1920 × 1080 | slide |

- **Enquadrar no rosto:** olhos a 36% do alto, rosto no centro. Nunca foto em que a pessoa mal aparece, nem foto de máscara. O script avisa quando o rosto ficou pequeno (aperte com `--zoom 1.5`) ou encostado na borda (troque a foto: não se inventa fundo).
- **Recortar os dois lados:** para tirar um poste ou objeto da borda, `--aparar` corta igual dos dois lados e a pessoa continua no centro. Cortar um lado só desloca as pessoas.
- **Áreas que o Instagram cobre:** a grade do perfil mostra o post em 3:4 (corta uns 3% de cada lado do 4:5); no 9:16, a interface cobre ~250 px no alto, ~420 a 450 px embaixo (os guias de mercado divergem; use a margem maior) e ~130 px na direita. Rosto e texto ficam fora. A folha `_conferencia.jpg` mostra essas faixas.
- **Grupo deitado no 4:5 ou no 9:16:** o grupo não cabe sem cortar gente. Com `--grupo`, o script faz um **cartão** (a foto inteira sobre o marinho `#111A21`). Ou proponha 4:3, 3:2 ou 1:1.
- **Foto pequena** (menos de 1080 px no lado usado): o script avisa que vai ampliar e perder nitidez. Avise a pessoa.
- Para slide, use também o `foco` e o `zoom` da skill `apresentacao-padrao-vmb`; esta ferramenta serve para entregar a foto já recortada.

### Luz ("tudo normal")

```bash
"$PY" "$S/luz.py" foto.jpg foto_luz.jpg --antes-depois folha.jpg
"$PY" "$S/luz.py" foto.jpg foto_luz.jpg --branco fundo --girar -0.5
```

- Luz pela pele (só sobe pele escura e desce pele estourada), branco pelas roupas brancas (metade da dominante), brilho de flash na pele pela metade, claridade leve, nitidez só nas bordas.
- `--branco fundo` quando as camisas não são brancas (camisa azul-clara puxaria a foto para o quente). `--branco nenhum` para não mexer na cor.
- `--girar` só por linha reta da cena (parede, porta, coluna), nunca por gente ou planta. No máximo meio grau, se as horizontais e as verticais discordarem.
- **Não faz e não se faz:** alisar pele até ficar plástica, afinar rosto ou corpo, mudar expressão, abrir olho fechado, trocar fundo. Se a pessoa pedir algo disso, diga que não é o padrão e por quê.
- Olho vermelho, pele em foto muito escura, tom de álbum: `references/retoque-avancado.md`.

### Escolher a foto

- Olhos abertos de todos, foto nítida (não tremida), luz razoável.
- Prefira quem pediu **sorrindo de boca fechada**; boca aberta foi recusada.
- Se houver mais de uma pessoa, confirme qual rosto é o de quem pediu.

## 6. Vídeo curto (Reels e Stories)

### O fluxo

| Passo | Quem | O quê |
|---|---|---|
| 1. Recebe | Claude | Cria `AAAA-MM-DD - assunto/` e põe o original em `bruto/`. **O original nunca é alterado.** Peça o arquivo original da câmera: o que passou pelo WhatsApp chega comprimido. |
| 2. Lê | Claude | `video_analisar.py`: ficha técnica, quadros a cada 0,5 a 2 s, folhas de contato, rosto em cada quadro, luz, cortes de cena, volume, silêncios, transcrição com tempo, rascunho da legenda e nitidez do rosto. |
| 3. Formato | Pessoa | Uma rodada curta de múltipla escolha: Reels ou Stories, duração, tom (leve, com "pop"; ou sério, sem som), legenda. O que já foi dito não se pergunta. |
| 4. Diagnóstico | Claude | Cada ponto com o tempo (`00:12`) e a correção proposta, mais o plano criativo (gancho, cortes, títulos, gráficos). Lista em `references/video.md`. |
| 5. Decide | Pessoa | Aprova, corta ou muda. **Confere o texto da legenda antes de ela ser queimada.** |
| 6. Edita | Claude | Escreve o `plano.json` e roda `video_editar.py`. Sai `editado/v1-reels.mp4`, os quadros de conferência e a capa. |
| 7. Revisor | outro agente | Um revisor independente, que só vê os quadros de conferência, aponta o que bloqueia (prompt em `references/video.md`). Corrija até não sobrar nada. |
| 8. Aprova | Pessoa | Assiste **no celular**. Pede ajuste (v2, v3...) ou aprova. **Quem publica é ela.** |

```bash
"$PY" "$S/video_analisar.py" "AAAA-MM-DD - assunto/bruto/VIDEO.MOV"
cp ~/.claude/skills/fotos-e-video-vmb/exemplo/plano-exemplo.json "AAAA-MM-DD - assunto/plano.json"   # e edite
"$PY" "$S/video_editar.py" "AAAA-MM-DD - assunto/plano.json"
```

- No `plano.json`, os tempos de `trechos`, `legenda` e `borrar` são do **original**; os de `textos`, `graficos` e `capa` são do vídeo **final**.
- **Tela com dado no vídeo:** `borrar` com mosaico grosso. Olhe os quadros de conferência com zoom; para ver o que o Mac ainda lê num quadro, `"$PY" "$S/cobrir_dados.py" --ler quadro.jpg`.
- **Texto em cima do rosto:** o `video_editar.py` avisa ("cobre o rosto"). Mude o `y` ou o tempo e rode de novo.
- **Áudio:** sai em −14 LUFS, o volume que o Instagram usa. **Música** a pessoa escolhe no próprio Instagram.
- **HDR do iPhone** (o padrão da câmera) é convertido para cor normal (SDR) pela conversão da Apple (`avconvert`). Sem isso, o vídeo fica lavado no Instagram.
- **Legenda:** blocos curtos (até umas 5 palavras), branca com contorno, palavras-chave em ciano, em ~0,775 da altura. Nome, sigla e número: conferir um a um; erro novo de empresa ou sigla entra no `glossario.json`.
- Efeitos mais elaborados (HyperFrames) e o detalhe de cada campo: `references/video.md`. Nada se instala sem o OK da pessoa.

## 7. Checklist antes de entregar

- [ ] O formato foi combinado e é o que está sendo entregue.
- [ ] Nenhum dado legível: conferência OK **e** olhei com zoom.
- [ ] Nenhum cliente identificável, nenhuma comissão, nenhuma tela de sistema descoberta.
- [ ] Rosto de quem pediu em destaque, centrado, fora das faixas que o Instagram cobre.
- [ ] Nada inventado (fundo, parede, teto); retoque "tudo normal".
- [ ] Arquivos sem EXIF e sem GPS (os scripts dizem "sem EXIF e sem GPS").
- [ ] Vídeo: legenda conferida pela pessoa, nada em cima do rosto, −14 LUFS, revisor independente sem bloqueio.
- [ ] Original intacto; a entrega é um arquivo novo.

## 8. Erros que já custaram correção

- **Borrão leve deixou número legível.** Agora é mosaico forte e conferência por leitura de texto.
- **Parede estendida e teto trocado por parede** para caber no 4:5 e no 9:16: ficou "horrível". Só o que a foto tem; vertical que não cabe vira cartão.
- **Recorte de um lado só** para tirar um poste deslocou as pessoas. Recorte os dois lados.
- **Foto de boca aberta** escolhida numa série: recusada. Prefira sorriso de boca fechada.
- **Pacote grande demais** (25 arquivos, quando se pediu uma foto de cada): entregue uma final por item; o resto só se pedirem.
- **Branco medido em camisa azul-clara** esquentou a foto. Use `--branco fundo`.
- **Pele alisada demais** numa foto que já vinha macia deu "cara de cera". Em foto macia, não alise.
- **Título em cima do rosto** e **legenda no queixo** no vídeo. O editor avisa; confira nos trechos com zoom.
