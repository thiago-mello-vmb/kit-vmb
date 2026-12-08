# Conferir antes de entregar

A conferência roda **antes** de a pessoa perguntar. Use a lista do tipo de material e diga na entrega o que foi conferido.

## Para todo material

- [ ] O que foi pedido está todo lá, na ordem pedida (confira o pedido ponto a ponto).
- [ ] Nada inventado; o que falta está escrito como "não confirmado" ou foi perguntado.
- [ ] 3 números conferidos com a fonte e listados (valor no material × valor na fonte).
- [ ] O mesmo número, período ou nome escrito igual em todo lugar.
- [ ] Formato brasileiro (R$ 1.234,56, 12,3%, 31/12/2026).
- [ ] Nenhum dado de cliente, comissão ou repasse; caso real anonimizado e o nome real buscado nos arquivos finais.
- [ ] Vocabulário da casa: "especialista", "Sistema VMB", nunca "blindagem patrimonial", lei pelo número.
- [ ] Sem travessão (—) como pontuação; frases curtas; siglas explicadas.
- [ ] O arquivo final está na pasta combinada, não numa pasta temporária.

## Apresentação (skill `apresentacao-padrao-vmb`)

- [ ] O roteiro cabe no tempo (cena ou slide de informação: 1 a 2 min; virada: 30 a 40 s).
- [ ] Uma ideia por slide; nenhum slide com cara de apostila.
- [ ] `motor/checa.py`: 0 com problema. `motor/audita_ds.py`: 0 bloqueante.
- [ ] Foto de cada slide olhada (não só o PDF).
- [ ] Rosto do palestrante visível em toda foto; telas com dados borradas; nenhuma linha clara entre fotos.
- [ ] Nenhum efeito depois do texto; troca sem piscar; até 2 animações por slide; Morph só onde conta a história.
- [ ] Movimento conferido num navegador de verdade (deck servido em localhost), porque o Chrome sem janela não anda as animações.
- [ ] Nenhum `position:relative` inline no `<section>`. HTML abaixo de 5 MB.
- [ ] Entregue o HTML (para apresentar) e o PDF (para validar; não leva as notas).

## Documento em PDF (skill `documento-pdf-vmb`)

- [ ] HTML e PDF gerados na mesma execução, com a mesma data.
- [ ] `confere_pdf.py` rodado: nenhuma página no meio de um capítulo com mais de 25% em branco sem motivo; termos proibidos e travessão zerados.
- [ ] Capa, cabeçalho e número de página certos; nenhuma tabela ou recado partido no meio da página.
- [ ] Premissas no topo de todo estudo com conta.
- [ ] PNG das páginas olhados (capa, uma de texto, uma de tabela).

## Painel (skill `painel-padrao-vmb`)

- [ ] Ficha respondida; número herói é um só.
- [ ] Totais recalculados das linhas, nunca copiados de uma célula de total.
- [ ] Fotos nos dois modos (claro e escuro) e no celular (390 e 320 px), nada cortado nem vazando.
- [ ] Teclado (anel de foco em todo botão), toque de 44 px, botão com verbo e objeto.
- [ ] Logo nítido e na proporção (≈ 8,5 : 1).
- [ ] O título de cada bloco é verdade nos números.
- [ ] Nada se mexe sozinho por mais de 5 s.

## Análise (skill `analise-de-dados-vmb`)

- [ ] A conferência em 6 itens: linhas depois de cada filtro; regra de cada métrica escrita; o que deve bater bate; vazios tratados e ditos; números plausíveis; o script roda de novo de cima a baixo.
- [ ] O n ao lado de toda taxa; nenhum ranking por taxa com menos de 30 casos por item.
- [ ] "Anda junto" não virou "causa".
- [ ] A métrica dita com todas as letras (P.A., prêmio, 1ª parcela, nº de apólices, receita).

## Foto, print e vídeo (skill `fotos-e-video-vmb`)

- [ ] Dado sensível coberto com mosaico forte e conferido por leitura de texto (OCR).
- [ ] Rosto da pessoa em destaque, sem cabeça cortada; recorte pelos dois lados.
- [ ] Retoque "tudo normal": sem pele plástica, sem mancha, sem fundo inventado.
- [ ] Original intacto, guardado à parte.
- [ ] Texto fora das áreas que o Instagram cobre; legenda conferida palavra a palavra.

## Página do Claude (guia `paginas-para-compartilhar.md`)

- [ ] HTML único, com imagens embutidas; abre sem servidor.
- [ ] Nenhum dado de cliente nem número que não pode sair da área.
- [ ] A pessoa sabe que o link é privado e que ela compartilha pelo menu da página.
