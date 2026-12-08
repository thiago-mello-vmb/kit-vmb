# Páginas para compartilhar (link do Claude)

No app Claude, aba Code, o Claude pode publicar um HTML como uma **página privada no claude.ai** (a ferramenta "Artifact"). Quem publica é a pessoa da conversa; o link nasce privado e só abre para outros quando ela compartilha pelo menu **Compartilhar** da página.

## Quando usar

| Situação | Use |
|---|---|
| Vai mostrar numa reunião, mandar para um grupo, abrir no celular sem baixar nada | Página do Claude |
| Vai anexar num e-mail, guardar, imprimir ou mandar para quem precisa validar | Arquivo (HTML único ou PDF) |
| Precisa atualizar o mesmo material várias vezes e todos verem a versão nova | Página do Claude, sempre no mesmo link |
| O conteúdo tem dado de cliente, comissão ou número que não pode sair da área | **Nenhum dos dois.** Agregue e tire o dado antes |

Se a sessão não tiver a ferramenta de publicar, entregue o HTML único: ele abre com dois cliques e vai por WhatsApp, e-mail ou Drive.

## Como fazer

1. **O arquivo é um HTML único:** CSS, JS, dados e imagens dentro (imagens em base64). Nada apontando para pasta do computador, senão as imagens somem para quem abre.
2. **Bibliotecas externas** só de `cdnjs.cloudflare.com`, `cdn.jsdelivr.net/npm/` ou `unpkg.com`, sempre com a versão exata (por exemplo, `echarts@5.5.1`). Fontes do Google Fonts.
3. **Claro e escuro:** o botão de tema da página do Claude muda o atributo `data-theme` do `<html>`. Escreva o CSS para obedecer a `:root[data-theme="dark"]` e `:root[data-theme="light"]`, além do atributo próprio do painel. O padrão de painel da skill `painel-padrao-vmb` já faz isso.
4. **`localStorage` só dentro de `try/catch`** (em janela anônima o acesso falha) e só para conveniência (o tema escolhido), nunca para guardar dado que importa.
5. **Tamanho:** até 16 MB. Deck com muita foto: comprima as fotos antes.
6. **Título curto** no `<title>` (2 a 4 palavras) e uma marca de versão no rodapé ("versão de 20/11/2026"), para todos saberem qual estão vendo.
7. **Publicar:** peça ao Claude para publicar o arquivo. **Para atualizar, publique o mesmo arquivo de novo**: o link continua o mesmo. Arquivo com outro nome cria outro link.
8. **Compartilhar:** quem compartilha é a pessoa, pelo menu da página, e é lá que ela escolhe quem tem acesso. O Claude não compartilha nem manda o link para ninguém. Antes de mandar o link para um grupo, peça a ela para confirmar no próprio menu quem consegue abrir.

## Regras

- **Publique só o que foi aprovado.** Página que outras pessoas já usam não se republica sem o OK de quem é dono dela.
- **Um dono por link.** Uma conversa cuida de cada página. Se outra conversa precisar mudar, avise antes, para não haver duas versões "no ar".
- **Registre os links** no `00 - Leia-me.md` ou no `00 - Estado.md` da pasta do projeto, com a data da última versão.
- **Nunca** publique dado de cliente, comissão, repasse ou número interno que não pode sair da área. O link pode ser repassado sem você saber.
- Antes de publicar, rode a conferência do tipo de material (`conferir-antes-de-entregar.md`).
