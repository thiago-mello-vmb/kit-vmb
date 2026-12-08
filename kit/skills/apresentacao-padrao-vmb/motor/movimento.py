# -*- coding: utf-8 -*-
"""Movimento das palestras (padrão aprovado na VMB em 14/11/2026).
Pedido dele: "o máximo de tecnologia e movimento, sem perder a essência ou atrapalhar a apresentação".

As três regras que ele cobrou depois da primeira versão:
  1. a troca de slide não pisca: o slide novo aparece por cima do anterior, que fica inteiro embaixo
     (isso já está no closerbase.py e vale para todo deck);
  2. nenhum efeito vem depois do texto: tudo começa junto com o slide (0,12 s); nada entra um por vez;
  3. diagrama se move em blocos inteiros, todos juntos, nunca peça por peça.

O que este arquivo põe no deck (classes e atributos para usar nos componentes):
  .mv-respira   foto que se aproxima devagar e para (8 s). Fotos de ponta a ponta. Nunca na foto que viaja no Morph.
  .mv-nitida    frase que sai do desfoque (1,1 s). Títulos da capa e dos atos, frase forte das viradas.
  .mv-lenta     junto com .mv-nitida, mais lenta (1,6 s). Só no fecho e na epígrafe.
  .mv-barra     barra de título que se desenha da esquerda (1 s).
  .mv-entra-dir foto do ato que entra pela direita (1,2 s).
  .mv-ponto     o ponto de agora no marcador da jornada acende e solta um anel.
  data-varre="0"  o bloco se revela da esquerda para a direita (1,5 s): quadrados de dado, linha do tempo.
  data-conta="0"  o número conta do zero até o valor escrito (1,4 s). Ex.: <span data-conta="0">R$ 1,2 mi</span>.
  .org-hub / .org-un (com --dx e --dy) / .org-linhas   organograma em blocos que saem do centro, todos juntos.

Uso: depois de D.save(caminho), chame poe_movimento(caminho).
Em ?static=1, na impressão (PDF) e com "reduzir movimento" no sistema, nada anima: o estado final é o da versão parada."""
import pathlib

MOV_CSS = """
/* movimento das palestras (14/11/2026) — tudo começa junto com o slide */
@keyframes mv-respira { from { transform: scale(1.09); } to { transform: none; } }
@keyframes mv-nitida { from { opacity: 0; filter: blur(14px); transform: translateY(10px); } to { opacity: 1; filter: none; transform: none; } }
@keyframes mv-barra { from { transform: scaleX(0); } to { transform: none; } }
@keyframes mv-entra-dir { from { opacity: 0; transform: translateX(80px); } to { opacity: 1; transform: none; } }
@keyframes mv-ponto { 0% { transform: scale(.2); } 55% { transform: scale(1.35); } 100% { transform: none; } }
@keyframes mv-sonar { 0% { opacity: .9; transform: scale(1); } 100% { opacity: 0; transform: scale(3.4); } }
section:is([data-deck-active], [data-deck-leaving]) .mv-respira { animation: mv-respira 8s cubic-bezier(.16,1,.3,1) both; }
section:is([data-deck-active], [data-deck-leaving]) .mv-nitida { animation: mv-nitida 1.1s cubic-bezier(.16,1,.3,1) .12s both; }
section:is([data-deck-active], [data-deck-leaving]) .mv-lenta { animation-duration: 1.6s; }
section:is([data-deck-active], [data-deck-leaving]) .mv-barra { transform-origin: left center; animation: mv-barra 1s cubic-bezier(.16,1,.3,1) .12s both; }
section:is([data-deck-active], [data-deck-leaving]) .mv-entra-dir { animation: mv-entra-dir 1.2s cubic-bezier(.16,1,.3,1) .12s both; }
section:is([data-deck-active], [data-deck-leaving]) .mv-ponto { animation: mv-ponto .8s cubic-bezier(.16,1,.3,1) .12s both; }
.mv-ponto::after { content: ""; position: absolute; inset: 0; border-radius: 50%; border: 2px solid #12B6D3; opacity: 0; pointer-events: none; }
section:is([data-deck-active], [data-deck-leaving]) .mv-ponto::after { animation: mv-sonar 1.6s ease-out .3s both; }
/* organograma: o centro aparece e os blocos saem dele, cada um inteiro, todos juntos */
@keyframes org-sai { from { opacity: 0; transform: translate(var(--dx), var(--dy)) scale(.4); } to { opacity: 1; transform: none; } }
@keyframes org-hub { from { opacity: 0; transform: scale(.6); } to { opacity: 1; transform: none; } }
@keyframes org-linhas { from { opacity: 0; } to { opacity: 1; } }
section:is([data-deck-active], [data-deck-leaving]) .org-hub { transform-box: view-box; animation: org-hub 1s cubic-bezier(.16,1,.3,1) .12s both; }
section:is([data-deck-active], [data-deck-leaving]) .org-un { transform-box: view-box; animation: org-sai 1.2s cubic-bezier(.16,1,.3,1) .12s both; }
section:is([data-deck-active], [data-deck-leaving]) .org-linhas { animation: org-linhas 1.2s ease-out .12s both; }
@media (prefers-reduced-motion: reduce) { .mv-ponto::after { animation: none !important; } }
@media print { .mv-ponto::after { animation: none !important; } }
"""

MOV_JS = """
(function () {   // na entrada do slide, os blocos com data-varre se revelam e os números com data-conta contam
  if (/static/.test(location.search) || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
  var deck = document.getElementById('deck'); if (!deck || !deck.animate) return;
  function conta(e, atraso) {
    var fim = e.getAttribute('data-final') || e.textContent; e.setAttribute('data-final', fim);
    var m = fim.match(/^([^0-9]*)([0-9]+)(,[0-9]+)?([^0-9]*)$/); if (!m) return;
    var dec = m[3] ? m[3].length - 1 : 0, alvo = parseFloat(m[2] + (m[3] ? '.' + m[3].slice(1) : ''));
    function fmt(v) { return m[1] + v.toFixed(dec).replace('.', ',') + m[4]; }
    var k = e._k = (e._k || 0) + 1; e.textContent = fmt(0); e.style.fontVariantNumeric = 'tabular-nums';
    setTimeout(function () { var t0 = null; function passo(ts) { if (e._k !== k) return; if (t0 === null) t0 = ts;
      var x = Math.min(1, (ts - t0) / 1400), y = 1 - Math.pow(1 - x, 3); e.textContent = x < 1 ? fmt(alvo * y) : fim;
      if (x < 1) requestAnimationFrame(passo); else e.style.fontVariantNumeric = ''; } requestAnimationFrame(passo); }, atraso);
  }
  function ativa(s) {
    Array.prototype.forEach.call(s.querySelectorAll('[data-varre]'), function (el) {
      if (el._mv) el._mv.cancel();
      el._mv = el.animate([{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' }],
                          { duration: 1500, delay: parseFloat(el.getAttribute('data-varre')) * 1000, easing: 'cubic-bezier(.45,0,.2,1)', fill: 'both' });
    });
    Array.prototype.forEach.call(s.querySelectorAll('[data-conta]'), function (el) { conta(el, parseFloat(el.getAttribute('data-conta')) * 1000); });
  }
  new MutationObserver(function (ms) { ms.forEach(function (mu) { var s = mu.target; if (s.parentNode !== deck) return;
    var on = s.hasAttribute('data-deck-active'); if (on && !s._mvOn) { s._mvOn = true; ativa(s); } else if (!on) { s._mvOn = false; } }); })
    .observe(deck, { subtree: true, attributes: true, attributeFilter: ['data-deck-active'] });
  var a = deck.querySelector(':scope > section[data-deck-active]'); if (a) { a._mvOn = true; ativa(a); }
})();
"""


def poe_movimento(path):
    """Acrescenta o CSS e o JS do movimento ao HTML salvo (depois do save, que já pôs o Morph no <style>)."""
    p = pathlib.Path(path)
    page = p.read_text(encoding="utf-8")
    assert page.count("</style></head>") == 1 and page.count("</body>") == 1
    page = page.replace("</style></head>", MOV_CSS + "</style></head>", 1).replace("</body>", f"<script>{MOV_JS}</script></body>", 1)
    p.write_text(page, encoding="utf-8")
