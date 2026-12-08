#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deck de exemplo do kit: um catálogo vivo de cada tipo de slide, com fotos fictícias geradas aqui mesmo.
Copie este arquivo para começar uma palestra nova e troque o texto e as fotos.

Uso: python3 build_exemplo.py saida.html [saida.pdf]
Precisa de: Python 3.9+, Pillow (pip install pillow). O PDF precisa do Google Chrome (ou defina CHROME=/caminho/do/chrome)."""
import sys, pathlib
AQUI = pathlib.Path(__file__).resolve().parent
MOTOR = AQUI.parent / "motor"
if not (MOTOR / "closerbase.py").exists():  # gerador copiado para a pasta do projeto: usa o motor da skill instalada
    MOTOR = pathlib.Path.home() / ".claude" / "skills" / "apresentacao-padrao-vmb" / "motor"
sys.path.insert(0, str(MOTOR))
from closerbase import *
from morph import DeckMorph
from componentes import *
from movimento import poe_movimento

FOTOS_EX = pathlib.Path(sys.argv[1]).resolve().parent / "fotos-ficticias" if len(sys.argv) > 1 else AQUI / "fotos"  # junto da saída, fora da skill


def fotos_ficticias():
    """Fotos de mentira (um fundo e uma silhueta), só para o exemplo rodar. Na palestra de verdade, use fotos reais com o rosto à vista."""
    from PIL import Image, ImageDraw
    FOTOS_EX.mkdir(exist_ok=True)
    tons = [((31, 58, 74), (120, 160, 170)), ((40, 44, 52), (150, 140, 120)), ((18, 60, 80), (90, 190, 210)),
            ((50, 40, 45), (190, 150, 140)), ((25, 50, 45), (130, 180, 150)), ((35, 35, 60), (150, 150, 200))]
    for k, (a, b) in enumerate(tons, 1):
        for nome, (W, H) in ((f"foto{k}.jpg", (1800, 1200)), (f"foto{k}-em-pe.jpg", (1200, 1800))):
            p = FOTOS_EX / nome
            if p.exists():
                continue
            im = Image.new("RGB", (W, H))
            dr = ImageDraw.Draw(im)
            for y in range(H):
                t = y / H
                dr.line([(0, y), (W, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))
            cx, cy, r = W // 2, int(H * 0.38), int(min(W, H) * 0.12)
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(235, 228, 220))
            dr.rounded_rectangle([cx - int(r * 2.1), cy + int(r * 1.3), cx + int(r * 2.1), H + 40], radius=r, fill=(235, 228, 220))
            im.save(p, "JPEG", quality=85)


fotos_ficticias()
usa_fotos(FOTOS_EX)
define_jornada(["O começo", "A escola", "O primeiro emprego", "A mudança", "Hoje"])

D = DeckMorph("Exemplo · palestra no padrão VMB", "VMB INVEST  |  EXEMPLO DO KIT")
add = D.add

FAIXAS = [("foto1.jpg", (0.5, 0.4), "Antes", None, True), ("foto2.jpg", (0.5, 0.4), "Depois", None, True),
          ("foto3.jpg", (0.5, 0.4), "Hoje", None, False)]

# 1-2 · capa e epígrafe: as três faixas viajam (Morph)
D.add_morph(capa("Evento · tema da palestra", "Título curto da palestra.", "O subtítulo em uma<br>ou duas linhas",
                 "Nome · cargo · 18/01/2027", FAIXAS, "Capa: sem os círculos padrão; três faixas de foto, o passado em tom marinho e o hoje em cor."))
D.add_morph(epigrafe("“Frase curta.”", "Autor · <em>Livro que você leu</em>",
                     'A frase que abre a história.<br><span style="color:#12B6D3;font-weight:700">E o que ela promete.</span>', FAIXAS,
                     "Epígrafe: as faixas da capa encolhem e viram quadros. Só autores que o palestrante leu."))

# 3 · começo pelo meio (cena escura)
add(cena("A mudança", "2020", "Comece pelo momento ==mais tenso da história.==",
         paras(["A cena da decisão, antes de explicar como se chegou lá.", "Uma frase de medo. **Uma frase de coragem.**",
                "Para entender por quê, preciso voltar ao começo."], escuro_=True),
         foto_cheia("foto4.jpg", 860, 1080, "Legenda curta sobre a foto", foco=(0.5, 0.35)),
         "Começo pelo meio: a cena mais forte primeiro; depois a história volta ao começo.", escuro_=True, rot="Começo pelo meio"))

# 4 · abertura de parte
add(ato, "1", "Quem sou eu", "A frase de apoio da parte", "Abertura de parte: o rótulo diz em que parte estamos.",
    "foto5.jpg", (0.5, 0.4), total=4)

# 5 · virada sem foto
add(virada("O começo", "A frase curta que prepara.", "A frase que pesa, ==com o destaque no fim.==",
           "Virada: fundo escuro, uma ideia só. A frase forte sai do desfoque.", rot="Uma virada", apoio="O apoio, em uma linha."))

# 6-7 · cena com foto viva -> virada em que a foto abre na tela inteira (Morph)
D.add_morph(cena("A escola", "2009", "Uma cena: texto à esquerda, ==foto à direita.==",
                 paras(["Três ou quatro frases curtas.", "O que aconteceu, **com um detalhe concreto**.", "O que isso mudou."])
                 + ferramenta("O que ficou ==desta fase.=="),
                 foto_viva("foto-mar", "foto6.jpg", 860, 1080, "Legenda curta", foco=(0.5, 0.4)),
                 "Cena com foto que vai viajar: no próximo slide ela abre na tela inteira.", fonte="Arquivo pessoal"))
D.add_morph(virada_foto("A escola", "O ano e o fato.", "A virada, ==com a foto atrás.==",
                        "A foto do slide anterior abre na tela inteira, escurecida.", "foto-mar", "foto6.jpg", (0.5, 0.4),
                        rot="A foto que abre", apoio="Uma linha de apoio."))

# 8 · virada simples entre dois Morph (evita que uma foto suma sem par)
add(virada("O primeiro emprego", "Entre duas passagens com Morph,", "um slide ==sem foto viva.==",
           "Separa duas passagens com Morph.", rot="Respiro"))

# 9-10 · mosaico -> uma das fotos abre num quadro (Morph)
def mosaico():
    return (f'<div style="display:flex;gap:6px">'
            + foto_cheia("foto1-em-pe.jpg", 427, 1080, "Foto em pé", d=2, foco=(0.5, 0.3))
            + '<div style="display:flex;flex-direction:column;gap:6px">'
            + foto_viva("foto-pe", "foto2-em-pe.jpg", 427, 537, "A que vai abrir", d=3, foco=(0.5, 0.3))
            + foto_cheia("foto3.jpg", 427, 537, "Outra foto", d=4, foco=(0.5, 0.4)) + '</div></div>')


D.add_morph(cena("O primeiro emprego", "2013", "Um mosaico ==de três fotos.==",
                 paras(["A divisão entre as fotos é **sempre escura** (6 px).", "Uma delas viaja para o próximo slide."]),
                 mosaico(), "Mosaico: a foto do meio abre num quadro no slide seguinte."))
D.add_morph(virada_quadro("O primeiro emprego", "A frase que prepara.", "A foto em pé abre ==num quadro.==",
                          "A foto em pé abre num quadro da altura da tela.", "foto-pe", "foto2-em-pe.jpg", (0.5, 0.3), "Legenda do quadro",
                          rot="O quadro"))

# 11 · abertura da parte 2
add(ato, "2", "O tema central", "Por quê, o quê, como e para quem", "Parte 2.", "foto3.jpg", (0.5, 0.4), total=4)


# 12 · slide de informação com cartões
def info(n):
    itens = [("escudo", "Por quê", "A pergunta que o tema responde.", False),
             ("lupa", "O quê", "O que a área faz, **em uma frase**.", True),
             ("pessoa", "Para quem", "Quem precisa disso.", False)]
    cards = [card(ic, t, x, i + 2, accent=acc, fs=26, tfs=32) for i, (ic, t, x, acc) in enumerate(itens)]
    inner = stack(heading("Rótulo do slide", "Título com ==o destaque no fim.==", 52), grid(cards, 3, 26),
                  rodape("O recado do slide: **uma frase**, parada, sem clique."), gap=40)
    return section(n, "Informação", "Slide de informação: moldura do closerbase, um visual dominante e o recado.", inner, "Fonte do dado · mês/ano")


add(info)


# 13 · dado concreto: quadrados que varrem e número que conta
def dado(n):
    esq = quadrados(100, 37, por_linha=20, tam=40, gap=10, legenda="Cada quadrado é **um cliente**. Em ciano, os que fecharam.")
    dir_ = numero_grande("37", "de cada **100 clientes**", destaque=True)
    inner = stack(heading("Gráfico concreto", "Cada quadrado ==é uma pessoa.==", 48),
                  f'<div style="display:grid;grid-template-columns:auto minmax(0,1fr);gap:96px;align-items:center">{esq}{dir_}</div>',
                  rodape("Porcentagem solta e janela móvel não funcionam: **conte pessoas ou reais**."), gap=40)
    return section(n, "Dado", "Os quadrados varrem da esquerda e o número conta, os dois juntos com o slide.", inner, "Dado fictício do exemplo")


add(dado)


# 14 · barras que sobem juntas
def barras(n):
    b = barras_em_pe([("2022", 0.2, "R$ 1", False), ("2023", 0.45, "R$ 2", False), ("2024", 0.7, "R$ 3", False), ("2025", 1.0, "R$ 4", True)])
    inner = stack(heading("Evolução", "As barras ==sobem juntas.==", 48), b,
                  rodape("Um gráfico por slide; o destaque em ciano, o resto em cinza."), gap=30)
    return section(n, "Barras", "Barras em pé com data-anima=cresce.", inner, "Dado fictício do exemplo")


add(barras)

# 15 · fecho
add(fecho("A frase da capa, de volta.", 'A resposta <span style="color:#12B6D3">em poucas palavras.</span>',
          "Uma linha final.", "Obrigado. Perguntas?", "O fecho responde à capa."))

if __name__ == "__main__":
    saida = sys.argv[1] if len(sys.argv) > 1 else str(AQUI / "exemplo.html")
    total = D.save(saida)
    poe_movimento(saida)
    print(total, "slides ·", pathlib.Path(saida).stat().st_size // 1024, "KB ·", saida)
    if len(sys.argv) > 2:
        print("PDF:", gerar_pdf(saida, sys.argv[2]) // 1024, "KB")
