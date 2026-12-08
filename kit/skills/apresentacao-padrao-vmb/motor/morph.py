# -*- coding: utf-8 -*-
"""Efeito Morph nos decks em HTML (01/11/2026).
É a técnica dos modelos animados do curso InfografiCompanies (a transição Transformar do PowerPoint): o mesmo objeto,
em dois slides seguidos, viaja da posição e do tamanho de um para os do outro; o que é novo entra suave.
Aqui ela usa a View Transitions API do navegador: Chrome e Edge desde 2023, Safari desde o 18. Onde não houver suporte,
o deck troca de slide do jeito de sempre. No PDF não há animação.
Fotos que se abrem (01/11/2026, as jogadas dos modelos Beijing, Adidas 03 e Mastercard): mf() põe uma foto como objeto do
Morph; a mesma foto, com o mesmo nome, abre do mosaico para a tela cheia, aproxima num detalhe (objeto maior que o slide),
vira quadro ao lado do texto ou encolhe para miniatura. Cada foto entra uma vez no arquivo (imagem()), por mais slides que use.

Uso:
    d = DeckMorph(titulo, left)
    d.add_morph(fn, ...)          # slide que participa do Morph (os vizinhos também precisam ser add_morph)
    m("nome", html, estilo)       # marca o objeto; o mesmo nome em slides seguidos = o mesmo objeto
    k = imagem(arquivo)           # registra a foto uma vez no deck
    mf("nome", k, x, y, w, h, foco)   # a foto como objeto do Morph, em pixels do slide (1920 x 1080)
Regras (as mesmas do PowerPoint): poucos objetos grandes por cena; nome único dentro do slide; o objeto que se move
não leva data-r (senão ele "sobe" de novo); o que é novo leva data-r e entra em sequência."""
import pathlib
from closerbase import Deck, CSS, JS

DUR = 900  # ms; o "lento" dos modelos

CSS_MORPH = f"""
section[data-deck-active] [data-morph] {{ view-transition-name: var(--vt); }}
.deck.vt > section {{ transition: none !important; }}
::view-transition-group(*) {{ animation-duration: {DUR}ms; animation-timing-function: cubic-bezier(.45,0,.2,1); }}
::view-transition-old(root), ::view-transition-new(root) {{ animation-duration: {DUR // 2}ms; }}
::view-transition-group(*), ::view-transition-image-pair(*) {{ overflow: clip; }}
::view-transition-old(*), ::view-transition-new(*) {{ width: 100%; height: 100%; object-fit: none; object-position: left top; overflow: clip; }}
::view-transition {{ clip-path: var(--vt-clip, none); }}
@media (prefers-reduced-motion: reduce) {{ ::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) {{ animation: none !important; }} }}
"""

JS_GO = """
  function rects(s) { var r = {}; s.querySelectorAll('[data-foto]').forEach(function (el) { r[el.style.getPropertyValue('--vt')] = el.getBoundingClientRect(); }); return r; }
  function fotos(r0, b) {  // a foto viaja viva: a caixa anda de onde estava na tela e o recorte (cover) acompanha a cada quadro
    var esc = deck.getBoundingClientRect().width / 1920;
    b.querySelectorAll('[data-foto]').forEach(function (el) {
      var de = r0[el.style.getPropertyValue('--vt')]; if (!de) return;
      var r1 = el.getBoundingClientRect(), L = el.offsetLeft, T = el.offsetTop;
      el.animate([{ left: L + (de.left - r1.left) / esc + 'px', top: T + (de.top - r1.top) / esc + 'px', width: de.width / esc + 'px', height: de.height / esc + 'px' },
                  { left: L + 'px', top: T + 'px', width: el.offsetWidth + 'px', height: el.offsetHeight + 'px' }],
                 { duration: DUR, easing: 'cubic-bezier(.45,0,.2,1)' });
    });
  }
  function go(n) { n = Math.max(0, Math.min(slides.length - 1, n));
    var a = slides[i], b = slides[n];
    var morph = n !== i && document.startViewTransition && a.hasAttribute('data-morph-slide') && b.hasAttribute('data-morph-slide')
                && !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!morph) { go0(n); return; }
    var r = deck.getBoundingClientRect();  // o que viaja de fora do slide não aparece nas faixas em volta dele
    document.documentElement.style.setProperty('--vt-clip', 'inset(' + Math.max(0, r.top) + 'px ' + Math.max(0, innerWidth - r.right) + 'px ' + Math.max(0, innerHeight - r.bottom) + 'px ' + Math.max(0, r.left) + 'px)');
    var r0 = rects(a);
    deck.classList.add('vt');
    var t = document.startViewTransition(function () { go0(n); slides.forEach(function (s) { s.removeAttribute('data-deck-leaving'); }); fotos(r0, b); });
    t.finished.then(function () { deck.classList.remove('vt'); }, function () { deck.classList.remove('vt'); });
  }
"""

assert JS.count("function go(n) {") == 1 and "  var start = parseInt(" in JS
JS_GO = JS_GO.replace("DUR", str(DUR))
JS_MORPH = JS.replace("function go(n) {", "function go0(n) {").replace("  var start = parseInt(", JS_GO + "  var start = parseInt(")


def m(nome, conteudo, estilo=""):
    """Objeto do Morph. nome: identificador CSS (letras, números e hífen), o mesmo em todos os slides em que ele aparece."""
    assert nome.replace("-", "").isalnum(), nome
    return f'<div data-morph="" style="--vt:{nome};{estilo}">{conteudo}</div>'


IMAGENS = {}  # (arquivo, zoom, tom) -> (classe CSS, data URI): cada foto entra uma vez no deck
FOTOS = {}    # nome do objeto -> foco (x, y), para o recorte ficar igual durante o movimento


def imagem(arquivo, larg=2400, qualidade=80, zoom=None, tom=None):
    """Registra a foto no deck e devolve a classe que mf() usa. larg: lado maior em pixels (2400 aguenta o zoom de 2x).
    zoom=(x0, y0, x1, y1) em frações: recorta antes, para aproximar de quem está na foto.
    tom=(escuro, meio, claro): a foto em duas cores (ex.: o passado em marinho)."""
    import io, base64
    from PIL import Image, ImageOps
    chave = (pathlib.Path(arquivo), zoom, tom)
    if chave not in IMAGENS:
        im = ImageOps.exif_transpose(Image.open(chave[0])).convert("RGB")
        if zoom:
            W, H = im.size
            im = im.crop((int(zoom[0] * W), int(zoom[1] * H), int(zoom[2] * W), int(zoom[3] * H)))
        im.thumbnail((larg, larg), Image.LANCZOS)
        if tom:
            im = ImageOps.colorize(ImageOps.grayscale(im), black=tom[0], mid=tom[1], white=tom[2])
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=qualidade, optimize=True, progressive=True)
        IMAGENS[chave] = (f"im{len(IMAGENS)}", "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode())
    return IMAGENS[chave][0]


def mf(nome, classe, x, y, w, h, foco=(0.5, 0.5), estilo=""):
    """Foto como objeto do Morph, em posição absoluta (em pixels do slide ou do quadro que a contém). Fora de 0..1920 x 0..1080
    ela fica estacionada e entra ou sai voando. Nenhum ancestral dela leva data-r (a subida mexeria na foto que viaja). O foco (0 a 1) é o ponto da foto que fica no recorte; o mesmo nome usa sempre o mesmo foco."""
    assert nome.replace("-", "").isalnum(), nome
    assert FOTOS.setdefault(nome, foco) == foco, f"{nome}: o foco muda entre slides"
    return (f'<div data-morph="" data-foto="" class="{classe}" role="img" style="--vt:{nome};position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
            f'background-size:cover;background-position:{foco[0] * 100:g}% {foco[1] * 100:g}%;{estilo}"></div>')


def css_fotos():
    """A foto no movimento: em vez de fundir duas imagens paradas (o recorte muda com a forma e deixa um "fantasma"),
    a camada da foto segue a própria foto viva, que fotos() anima no slide novo; a versão antiga some."""
    if not FOTOS:
        return ""
    # o texto que sai e o que entra por cima das fotos não se cruzam: sai no primeiro terço, entra na segunda metade
    out = ("@keyframes vt-sai { to { opacity: 0; } }\n@keyframes vt-entra { from { opacity: 0; } }\n"
           f"::view-transition-old(*):only-child {{ opacity: 1; animation: vt-sai {DUR // 3}ms ease-out both; }}\n"
           f"::view-transition-new(*):only-child {{ animation: vt-entra {DUR // 2}ms ease-in {DUR // 2}ms both; }}\n")
    out += "".join(f".{c}{{background-image:url({u})}}\n" for c, u in IMAGENS.values())
    for nome in FOTOS:
        out += (f"::view-transition-group({nome}), ::view-transition-new({nome}) {{ animation: none; }}\n"
                f"::view-transition-old({nome}) {{ animation: none; opacity: 0; }}\n")
    return out


class DeckMorph(Deck):
    """Deck do closerbase com o Morph ligado entre slides marcados com add_morph."""

    def add_morph(self, fn, *a, **k):
        self.add(fn, *a, **k)
        self.S[-1] = self.S[-1].replace("<section ", '<section data-morph-slide="" ', 1)

    def save(self, path):
        n = super().save(path)
        p = pathlib.Path(path)
        page = p.read_text(encoding="utf-8")
        page = page.replace(f"<style>{CSS}</style>", f"<style>{CSS}{CSS_MORPH}{css_fotos()}</style>", 1).replace(f"<script>{JS}</script>", f"<script>{JS_MORPH}</script>", 1)
        assert CSS_MORPH in page and "function go0(n)" in page
        p.write_text(page, encoding="utf-8")
        return n
