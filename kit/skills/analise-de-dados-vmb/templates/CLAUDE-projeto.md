# Análise: {{tema}}

> Regras desta pasta. O método completo está na skill `analise-de-dados-vmb`; leia-a antes de continuar.

## Contexto

- **Pergunta de negócio:** {{a decisão que sai desta análise}}
- **Quem vai ler:** {{quem pediu / sócios / assessores / cliente}}
- **Fonte:** {{Sistema VMB, exportação de dd/mm/aaaa}} · **Período:** {{...}}
- **Métrica principal:** {{P.A. / prêmio / 1ª parcela / apólices}}. **Data que vale:** {{venda / emissão / implantação}}
- **Fica de fora:** {{cancelados, recusados, testes...}}

## Pastas

- `dados/`: cópia do original. **Nunca alterar.** O que for derivado vai em `dados/derivados/`.
- `analise.py`: o código, em blocos `# %% Pergunta: ...`. Precisa rodar de cima a baixo com `~/.venvs/kit-vmb/bin/python analise.py`.
- `saidas/`: gráficos e tabelas, numerados na ordem do relatório.
- `relatorio.html`: a entrega, só com agregados.

## Regras

- Uma pergunta por vez: pergunta → código curto → rodar → revisão crítica → interpretação → próxima.
- Código curto, sem comentário que repete o código. O raciocínio vai nas frases de interpretação, não em comentários.
- Toda transformação termina mostrando uma amostra das colunas afetadas.
- Nunca imprimir a tabela inteira: use `.head()`, `.shape`, `perfil()`.
- Nome, CPF, telefone e e-mail de cliente não aparecem em saída, gráfico nem relatório.
- Ao continuar a análise, as novas perguntas entram **antes** da conclusão, e a conclusão é atualizada.

## Achados até agora

(Atualizar a cada sessão: achado, número e n.)

## Pendências e dúvidas para quem pediu
