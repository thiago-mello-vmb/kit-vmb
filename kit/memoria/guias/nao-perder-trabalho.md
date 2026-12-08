# Não perder trabalho

## 1. Onde guardar

- **O trabalho fica na pasta do projeto**, de preferência no Google Drive da área (o app Google Drive para computador mostra o Drive como pasta do Mac). Gerador, Markdown, fotos escolhidas, HTML e PDF finais: tudo lá.
- **Pasta temporária só para rascunho e teste.** Ela some sem aviso. Já se perderam entregas inteiras e scripts que um procedimento citava porque ficaram só lá.
- **Dado com cliente** fica fora do Drive, em `~/Documents/Análises VMB/AAAA-MM-DD_tema/`, no Mac da pessoa.
- **Uma subpasta por item**, com o nome do item. O nome dos arquivos repete o nome da subpasta.

## 2. O `00 - Leia-me.md` e o `00 - Estado.md`

- **Leia-me:** o mapa da pasta. O que é cada arquivo, como gerar de novo (o comando), os links publicados.
- **Estado:** uma página só, sempre atual, que diz onde a conversa está. Reescreva inteira, não acumule. Seções:
  1. Objetivo (uma linha).
  2. Onde estamos (até 3 linhas).
  3. Decisões da pessoa que valem hoje (data e decisão; a decisão trocada sai).
  4. Pronto (o caminho do arquivo e a prova: teste que passa, foto, OK dela).
  5. Próximo passo.
  6. O que depende da pessoa.
  7. O que não fazer (pedidos de "não mexa", formatos recusados).
  8. Armadilhas (o que já deu errado e como evitar).
  9. Onde estão os arquivos.
- **Quando atualizar o estado:** ao fim de cada entrega, antes de uma pausa longa, antes de a conversa ser compactada e quando a pessoa pedir. Conversa com mais de umas 200 mensagens sem estado já está em risco.
- **Passar para uma conversa nova:** escreva uma nota curta (até 350 palavras) com o propósito da próxima conversa, apontando para o Estado, o Leia-me e os arquivos, em vez de copiar o conteúdo. Cópia fica velha.

## 3. Gerador que muda muito: Git fora do Drive

Para código que gera material (um `build_<nome>.py`, um `documento.py` com ajustes), o Git deixa voltar uma versão sem retrabalho. O repositório fica **fora do Drive** (o Drive e o Git brigam pelos mesmos arquivos):

```bash
git init --bare "$HOME/dev/<projeto>.git"
git --git-dir="$HOME/dev/<projeto>.git" --work-tree="<pasta do gerador>" add <arquivo>
git --git-dir="$HOME/dev/<projeto>.git" --work-tree="<pasta do gerador>" commit -m "o que mudou e por quê"
```

- Antes de mexer: `status`. Depois: ler o `diff`, testar o gerador e registrar só os seus arquivos.
- Voltar um arquivo: registre o estado atual, depois `restore --source=<registro> -- <arquivo>`, e registre a volta.
- Nunca `reset`, `rebase`, `clean` nem `checkout` da pasta inteira: outras conversas podem estar mexendo nos mesmos arquivos.
- Fora do Git: imagens, fontes e PDFs.

## 4. Duas conversas, o mesmo arquivo

- Uma conversa é dona de cada gerador, padrão ou link publicado. Antes de outra mexer, avise na dona.
- Ao abrir um arquivo que outra conversa usa, confira se ele mudou desde a última leitura.

## 5. Mover ou apagar pasta no Drive

- **Mover:** copie, confira a cópia (por exemplo, comparando o `shasum -a 256` de cada arquivo, com os nomes normalizados), teste o gerador no lugar novo e só depois apague a original.
- **Apagar:** pelo navegador (drive.google.com), não pelo Finder. Pelo Finder, uma pasta apagada já voltou sozinha.
- O Claude não apaga a pasta de trabalho da própria conversa. Quem apaga é a pessoa.
- **Ação em massa** (muitos arquivos): lista do que vai acontecer, OK, teste num lote pequeno e lista para desfazer.
