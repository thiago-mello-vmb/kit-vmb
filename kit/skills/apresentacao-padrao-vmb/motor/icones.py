# -*- coding: utf-8 -*-
"""Ícones planos do curso do closer (VMB, tema claro).
Grade 64×64, contorno azul-marinho grosso e preenchimentos em ciano, âmbar, verde e coral.
Não reaproveita nada das ilustrações do curso de sucessão."""

INK = "#16232F"
P, PL, A, G, R, W = "#2EC4DD", "#CDEFF6", "#F5B940", "#45B87B", "#EE7B6A", "#FFFFFF"
S = f'stroke="{INK}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'


def _pessoa(x, y, s=1.0, cor=P, pele=A):
    r = 7 * s
    return (f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{pele}" {S}/>'
            f'<path d="M{x-12*s:.1f} {y+27*s:.1f} C{x-12*s:.1f} {y+15*s:.1f} {x-6*s:.1f} {y+10*s:.1f} {x} {y+10*s:.1f} '
            f'C{x+6*s:.1f} {y+10*s:.1f} {x+12*s:.1f} {y+15*s:.1f} {x+12*s:.1f} {y+27*s:.1f} Z" fill="{cor}" {S}/>')


I = {
    "predio": f'<path d="M7 24 L32 9 L57 24 Z" fill="{PL}" {S}/><rect x="9" y="24" width="46" height="6" fill="{P}" {S}/>'
              + "".join(f'<rect x="{x}" y="30" width="6" height="18" fill="{W}" {S}/>' for x in (13, 24, 35, 46))
              + f'<rect x="7" y="48" width="50" height="7" fill="{P}" {S}/><circle cx="32" cy="18" r="2.5" fill="{INK}"/>',
    "pessoa": _pessoa(32, 18, 1.35),
    "familia": _pessoa(20, 16, 1.0, P) + _pessoa(44, 16, 1.0, G) + _pessoa(32, 32, 0.75, R),
    "casal": _pessoa(21, 18, 1.1, P) + _pessoa(43, 18, 1.1, G),
    "escudo": f'<path d="M32 6 L54 14 V30 C54 44 44 53 32 58 C20 53 10 44 10 30 V14 Z" fill="{P}" {S}/>'
              f'<path d="M22 32 L29 39 L43 24" fill="none" stroke="{W}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
    "grafico": f'<rect x="8" y="38" width="11" height="18" fill="{PL}" {S}/><rect x="26" y="28" width="11" height="28" fill="{P}" {S}/>'
               f'<rect x="44" y="16" width="11" height="40" fill="{G}" {S}/><path d="M8 26 L24 16 L33 21 L52 7" fill="none" {S}/>'
               f'<path d="M44 7 H52 V15" fill="none" {S}/>',
    "casa": f'<path d="M8 30 L32 10 L56 30" fill="none" {S}/><path d="M14 26 V56 H50 V26 L32 12 Z" fill="{W}" {S}/>'
            f'<path d="M6 31 L32 9 L58 31" fill="none" stroke="{R}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<rect x="27" y="38" width="10" height="18" fill="{A}" {S}/><rect x="18" y="32" width="8" height="8" fill="{PL}" {S}/>',
    "moedas": "".join(f'<ellipse cx="26" cy="{y}" rx="16" ry="5.5" fill="{A}" {S}/>' for y in (50, 43, 36, 29))
              + f'<circle cx="45" cy="24" r="12" fill="{A}" {S}/><text x="45" y="30" text-anchor="middle" font-family="Arial,sans-serif" font-size="17" font-weight="800" fill="{INK}">$</text>',
    "documento": f'<path d="M14 6 H40 L52 18 V58 H14 Z" fill="{W}" {S}/><path d="M40 6 V18 H52" fill="{PL}" {S}/>'
                 f'<rect x="20" y="24" width="24" height="5" fill="{P}" stroke="none"/>'
                 + "".join(f'<path d="M20 {y} H46" {S}/>' for y in (36, 43, 50)),
    "chave": f'<circle cx="20" cy="32" r="12" fill="{A}" {S}/><circle cx="20" cy="32" r="4" fill="{W}" {S}/>'
             f'<path d="M32 32 H58 M50 32 V41 M42 32 V39" fill="none" {S}/>',
    "balanca": f'<path d="M32 10 V54 M18 54 H46 M12 18 H52" fill="none" {S}/>'
               f'<path d="M12 18 L5 34 H19 Z M52 18 L45 34 H59 Z" fill="{PL}" {S}/><path d="M5 34 A7 5 0 0 0 19 34 Z M45 34 A7 5 0 0 0 59 34 Z" fill="{P}" {S}/>'
               f'<circle cx="32" cy="10" r="4" fill="{A}" {S}/>',
    "alerta": f'<path d="M32 7 L59 54 H5 Z" fill="{A}" {S}/><path d="M32 24 V38" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
              f'<circle cx="32" cy="46" r="3" fill="{INK}"/>',
    "ampulheta": f'<path d="M16 6 H48 M16 58 H48" {S}/><path d="M19 6 C19 22 30 26 30 32 C30 38 19 42 19 58 H45 C45 42 34 38 34 32 C34 26 45 22 45 6 Z" fill="{W}" {S}/>'
                 f'<path d="M23 54 C25 46 30 44 32 40 C34 44 39 46 41 54 Z" fill="{A}"/><path d="M25 14 H39 C37 20 34 22 32 24 C30 22 27 20 25 14 Z" fill="{A}"/>',
    "balao": f'<path d="M6 12 H40 V36 H20 L11 44 V36 H6 Z" fill="{P}" {S}/>'
             f'<path d="M26 26 H58 V48 H52 V56 L44 48 H26 Z" fill="{PL}" {S}/>'
             + "".join(f'<circle cx="{x}" cy="37" r="2.5" fill="{INK}"/>' for x in (35, 42, 49)),
    "calendario": f'<rect x="8" y="12" width="48" height="44" rx="4" fill="{W}" {S}/><path d="M8 16 Q8 12 12 12 H52 Q56 12 56 16 V24 H8 Z" fill="{P}" {S}/>'
                  f'<path d="M20 6 V16 M44 6 V16" {S}/>'
                  + "".join(f'<rect x="{x}" y="{y}" width="7" height="6" fill="{A if (x, y) == (38, 42) else PL}" stroke="none"/>' for x in (16, 27, 38) for y in (31, 42)),
    "cofre": f'<rect x="8" y="10" width="48" height="42" rx="4" fill="{W}" {S}/><circle cx="32" cy="31" r="11" fill="{P}" {S}/>'
             f'<path d="M32 22 V31 L38 35" fill="none" stroke="{W}" stroke-width="3" stroke-linecap="round"/><path d="M14 52 V58 M50 52 V58" {S}/>',
    "maleta": f'<rect x="7" y="20" width="50" height="34" rx="4" fill="{P}" {S}/><path d="M24 20 V13 H40 V20" fill="none" {S}/>'
              f'<path d="M7 34 H57" {S}/><rect x="28" y="30" width="8" height="9" fill="{A}" {S}/>',
    "clinica": f'<rect x="10" y="18" width="44" height="38" fill="{W}" {S}/><path d="M6 18 H58" {S}/><rect x="22" y="6" width="20" height="12" fill="{PL}" {S}/>'
               f'<path d="M32 26 V42 M24 34 H40" stroke="{R}" stroke-width="6" stroke-linecap="round"/><rect x="27" y="46" width="10" height="10" fill="{A}" {S}/>',
    "coracao": f'<path d="M32 54 C8 38 6 26 10 18 C15 9 27 9 32 19 C37 9 49 9 54 18 C58 26 56 38 32 54 Z" fill="{R}" {S}/>'
               f'<path d="M14 32 H24 L28 24 L34 40 L38 32 H50" fill="none" stroke="{W}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>',
    "alvo": f'<circle cx="30" cy="34" r="22" fill="{W}" {S}/><circle cx="30" cy="34" r="14" fill="{PL}" {S}/><circle cx="30" cy="34" r="6" fill="{R}" {S}/>'
            f'<path d="M30 34 L54 10 M46 10 H54 V18" fill="none" {S}/>',
    "globo": f'<circle cx="32" cy="32" r="24" fill="{PL}" {S}/><path d="M8 32 H56 M32 8 C22 20 22 44 32 56 C42 44 42 20 32 8" fill="none" {S}/>'
             f'<path d="M12 20 H52 M12 44 H52" fill="none" stroke="{INK}" stroke-width="2"/>',
    "lampada": f'<path d="M32 6 C20 6 13 15 13 25 C13 33 19 37 22 43 H42 C45 37 51 33 51 25 C51 15 44 6 32 6 Z" fill="{A}" {S}/>'
               f'<rect x="23" y="43" width="18" height="8" fill="{W}" {S}/><path d="M26 56 H38" {S}/>',
    "trofeu": f'<path d="M20 8 H44 V24 C44 32 38 37 32 37 C26 37 20 32 20 24 Z" fill="{A}" {S}/>'
              f'<path d="M20 13 H11 C11 23 15 27 20 27 M44 13 H53 C53 23 49 27 44 27" fill="none" {S}/>'
              f'<path d="M32 37 V46" {S}/><rect x="20" y="46" width="24" height="10" fill="{P}" {S}/>',
    "carteira": f'<path d="M10 18 L42 8 L46 18" fill="{PL}" {S}/><rect x="8" y="18" width="48" height="36" rx="4" fill="{P}" {S}/>'
                f'<path d="M40 30 H56 V42 H40 A6 6 0 0 1 40 30 Z" fill="{W}" {S}/><circle cx="42" cy="36" r="2.5" fill="{INK}"/>',
    "lupa": f'<circle cx="27" cy="27" r="17" fill="{PL}" {S}/><path d="M39 39 L56 56" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M19 27 A8 8 0 0 1 27 19" fill="none" stroke="{W}" stroke-width="3" stroke-linecap="round"/>',
    "check": f'<circle cx="32" cy="32" r="24" fill="{G}" {S}/><path d="M21 33 L29 41 L44 24" fill="none" stroke="{W}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
    "seta": f'<path d="M8 32 H50 M38 20 L52 32 L38 44" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
    "piramide": f'<path d="M32 6 L58 56 H6 Z" fill="{PL}" {S}/><path d="M19 31 H45" {S}/><path d="M12.5 44 H51.5" {S}/>'
                f'<path d="M19 31 L12.5 44 H51.5 L45 31 Z" fill="{P}" {S}/>',
}

FUNDOS = {"ciano": "#E3F6FA", "ambar": "#FDF1D8", "verde": "#E1F4EA", "coral": "#FCE7E3", "cinza": "#EEF2F4", "branco": "#FFFFFF"}


def icone(nome, size=96, fundo="ciano", d=1):
    """Ícone num disco de fundo suave. fundo=None: sem disco."""
    corpo = I[nome]
    if fundo:
        bg = f'<circle cx="32" cy="32" r="31" fill="{FUNDOS[fundo]}"/>'
        inner = f'<g transform="translate(9.6 9.6) scale(0.7)">{corpo}</g>'
    else:
        bg, inner = "", corpo
    return (f'<svg viewBox="0 0 64 64" width="{size}" height="{size}" style="flex:none;display:block" aria-hidden="true" data-pop="" data-d="{d}">'
            f'{bg}{inner}</svg>')


# ---------------------------------------------------------------- versão de traço (sóbria)
import re as _re


def icone_linha(nome, size=48, cor=INK, sw=2.2, d=1):
    """Mesmo desenho, só em traço fino de uma cor, sem preenchimento e sem disco."""
    s = I[nome]

    def elem(m):
        tag = m.group(0)
        fill = _re.search(r'fill="([^"]+)"', tag)
        fv = fill.group(1) if fill else None
        pequeno = _re.search(r'\br="(\d+(\.\d+)?)"', tag) and float(_re.search(r'\br="(\d+(\.\d+)?)"', tag).group(1)) <= 3
        if tag.startswith("<text") or (fv == INK and pequeno):
            tag = _re.sub(r'fill="[^"]+"', f'fill="{cor}"', tag)
        else:
            tag = _re.sub(r'fill="[^"]+"', 'fill="none"', tag)
            if 'stroke="none"' in tag:
                tag = tag.replace('stroke="none"', f'stroke="{cor}" stroke-width="{sw}"')
        tag = _re.sub(r'stroke="(?!none)[^"]+"', f'stroke="{cor}"', tag)
        tag = _re.sub(r'stroke-width="[^"]+"', f'stroke-width="{sw}"', tag)
        if "stroke=" not in tag and not tag.startswith("<text") and 'fill="none"' in tag:
            tag = tag.replace("<", f'<', 1).replace(" ", f' stroke="{cor}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" ', 1)
        return tag

    corpo = _re.sub(r"<(path|rect|circle|ellipse|line|polygon|text)\b[^>]*>", elem, s)
    return (f'<svg viewBox="0 0 64 64" width="{size}" height="{size}" style="flex:none;display:block" aria-hidden="true" data-r="" data-d="{d}">'
            f'{corpo}</svg>')
