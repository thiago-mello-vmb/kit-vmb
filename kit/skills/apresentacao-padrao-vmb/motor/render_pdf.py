"""Renderiza as páginas de um PDF em PNG (01.png, 02.png...), para olhar a foto de cada slide.
A escala é sobre 1920 px de largura (0,5 dá 960 px). Usa PyMuPDF (fitz).
Guardado aqui a pedido da central de método (15/11/2026).
Uso: python3 render_pdf.py arquivo.pdf pasta escala"""
import sys, pathlib, fitz
pdf, pasta, esc = sys.argv[1], pathlib.Path(sys.argv[2]), float(sys.argv[3])
pasta.mkdir(parents=True, exist_ok=True)
doc = fitz.open(pdf)
for i, pg in enumerate(doc):
    pg.get_pixmap(matrix=fitz.Matrix(esc * 1920 / pg.rect.width, esc * 1920 / pg.rect.width)).save(pasta / f"{i + 1:02d}.png")
print(len(doc), "páginas", doc[0].rect)
