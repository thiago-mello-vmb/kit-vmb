# Ferramentas do kit

O que o kit instalou, para que serve cada coisa e o que fazer quando algo falha. Conferir tudo de uma vez: `zsh ~/.claude/vmb/conferir.sh`.

## O que está instalado

| Ferramenta | Onde | Para quê |
|---|---|---|
| Python do kit | `~/.venvs/kit-vmb/bin/python` | Roda os scripts de todas as skills. Use sempre ele (ou a variável `PY`) |
| Pillow | no Python do kit | Fotos: recorte, enquadramento, fotos fictícias dos exemplos |
| PyMuPDF (`fitz`) | no Python do kit | Ler, medir, juntar, dividir e virar imagem as páginas de um PDF |
| markdown | no Python do kit | Transforma o texto dos documentos em HTML |
| pandas, numpy, scipy, statsmodels, scikit-learn, pingouin | no Python do kit | Análise de dados, testes e projeção |
| matplotlib, seaborn | no Python do kit | Gráficos do relatório de análise |
| openpyxl | no Python do kit | Excel formatado |
| OpenCV | no Python do kit | Fotos e vídeo: mosaico, detecção, medidas de imagem |
| Google Chrome | `/Applications/Google Chrome.app` | Gera os PDFs (impressão sem janela) e as fotos de conferência |
| Ferramentas da Apple | `xcode-select` | python3, git e swift (o swift usa a visão do próprio macOS para achar rosto e texto) |
| ffmpeg (opcional) | Homebrew | Vídeo: cortar, juntar, legenda, áudio |

## Receitas que todas as skills usam

**PDF a partir de um HTML** (o Chrome sem janela imprime):

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu \
  --use-mock-keychain --user-data-dir="$(mktemp -d)" \
  --no-pdf-header-footer --virtual-time-budget=30000 --print-to-pdf=saida.pdf "file:///caminho/simples/entrada.html"
```

- **Sempre com `--use-mock-keychain` e um `--user-data-dir` temporário.** Sem eles, o Chrome sem janela pode ficar parado esperando o acesso ao Chaveiro do macOS ou disputar o perfil do Chrome que a pessoa está usando. Os scripts das skills já fazem isso.
- Caminho com acento ou espaço falha às vezes: copie o HTML para uma pasta temporária com nome simples antes (os scripts das skills já fazem isso).
- O tamanho da página vem do `@page` do CSS (A4 nos documentos, 1920×1080 nos slides).

**Foto da tela de um HTML** (para conferir):

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --use-mock-keychain --user-data-dir="$(mktemp -d)" \
  --force-prefers-reduced-motion --window-size=1440,1800 --screenshot=foto.png "file:///caminho/pagina.html"
```

- `--force-prefers-reduced-motion` para os números não saírem no meio da contagem.
- O Chrome sem janela não abre com menos de uns 500 px de largura: para o celular, ponha a página num `iframe` de 390 px (o `fotos.sh` do painel faz isso).
- Ele também **não anda as animações** com o tempo: o movimento de um deck se confere num navegador de verdade, com o deck servido em localhost (`python3 -m http.server` na pasta do deck).

**Páginas de um PDF em imagem** (para olhar):

```bash
~/.venvs/kit-vmb/bin/python -c "import fitz,sys; d=fitz.open(sys.argv[1]); [p.get_pixmap(matrix=fitz.Matrix(1,1)).save(f'pagina-{i+1:02d}.png') for i,p in enumerate(d)]" arquivo.pdf
```

**Juntar ou dividir PDF:**

```python
import fitz
novo = fitz.open()
for f in ["a.pdf", "b.pdf"]:
    novo.insert_pdf(fitz.open(f))
novo.save("junto.pdf")
```

## Problemas comuns

| Sintoma | Causa e saída |
|---|---|
| `xcrun: error: invalid active developer path` | Faltam as ferramentas da Apple: `xcode-select --install` |
| `No module named 'fitz'` (ou `pandas`, `PIL`) | O script rodou com outro Python. Use `~/.venvs/kit-vmb/bin/python`; se o erro continuar, rode de novo o `instalar.sh` da pasta do kit (caminho em `~/.claude/vmb/ORIGEM`) |
| O PDF ou a foto da tela nunca termina | O Chrome sem janela parou no Chaveiro do macOS ou no perfil da pessoa. Use `--use-mock-keychain` e um `--user-data-dir` temporário |
| PDF em branco ou sem as fotos | Imagem apontando para pasta em vez de embutida; ou o Chrome terminou antes de carregar. Embuta as imagens (base64) e aumente `--virtual-time-budget` |
| PDF com letra diferente | Sem internet na hora de gerar, o Chrome não baixa Montserrat e Inter. Gere de novo com internet |
| Foto da tela com número "pela metade" | Faltou `--force-prefers-reduced-motion` |
| Slide "pula" para baixo na tela, mas o PDF está certo | `position:relative` inline no `<section>`. Tire |
| Erro de sintaxe em f-string no Python 3.9 | Barra invertida dentro da expressão da f-string. Monte o texto antes, numa variável |
| Deck não abre no celular ou demora | HTML acima de 5 MB. Comprima as fotos |
| Script pede permissão para pasta (Documentos, Área de Trabalho) | É o macOS. Autorize o app Claude em Ajustes do Sistema > Privacidade e Segurança > Arquivos e Pastas |

## Instalar mais alguma coisa

Nada se instala sem o OK da pessoa. Antes de propor uma ferramenta nova: diga o que é, de onde vem, quanto pesa e o que ela resolve que o kit não resolve. Pacote Python vai no Python do kit (`~/.venvs/kit-vmb/bin/python -m pip install <pacote>`), nunca no Python do sistema.
