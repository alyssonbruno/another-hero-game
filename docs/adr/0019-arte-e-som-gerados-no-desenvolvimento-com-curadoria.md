# ADR 0019: Arte e som gerados no desenvolvimento com curadoria

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-03](../sessoes/2026-12-11-03-pendencias-do-gdd.md)
- **Quem decidiu:** a pessoa responsável, que aceitou a recomendação A3 do guia de arquitetura
  (resposta "Todo áudio no GCP", item 22 de o log da sessão 2026-12-11-03, em "Decisões e porquês")

## Contexto

A arte 2D e o som do jogo vêm de modelos de IA generativa (guia de arquitetura, Seções 4 e 5). A
dúvida A3 era quando gerar: durante o desenvolvimento, com os arquivos empacotados no app, ou em
tempo de jogo (por exemplo, um retrato único a cada nascimento).

## Opções consideradas

- **(A) Gerar durante o desenvolvimento, com curadoria humana.** Custo previsível; cada asset é
  revisado e editado por uma pessoa; sem retrato único por personagem.
- **(B) Gerar em tempo de jogo.** Retrato único por nascimento; custo por jogador, dependência de
  um serviço externo no momento do jogo e conteúdo sem revisão.

## Decisão

Arte e som são gerados durante o desenvolvimento, com curadoria e edição humanas, e entram no
pacote do app.

- Os prompts e a folha de estilo ficam versionados em `assets-src/prompts/`, com o modelo e a
  versão usados em cada asset.
- A geração em tempo de jogo (opção B) fica como recurso possível depois do lançamento, a
  reavaliar com preço publicado e cota por conta.

## Consequências

- Todo asset passa por uma pessoa antes de entrar em `assets/`, o que também fortalece a autoria
  humana.
- O tamanho do app cresce com os assets; um pacote extra (CDN ou DLC) pode vir depois.
- A licença dos assets segue a ADR 0022.

## Referências

- [Guia de arquitetura](../design/ARQUITETURA.md), Seções 4 e 8 (A3).
