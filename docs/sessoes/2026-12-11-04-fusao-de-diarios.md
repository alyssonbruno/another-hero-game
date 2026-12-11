# Sessão 2026-12-11-04: D-17: regras da fusão de diários

- **Data:** 2026-12-11
- **Situação:** aberta
- **Ramo:** `claude/zen-hamilton-ezyxij`
- **Commit base:** `a235d22c738a`
- **Log anterior:** [2026-12-11-03 (pendencias-do-gdd)](2026-12-11-03-pendencias-do-gdd.md)
- **Participantes:** a pessoa responsável e um agente de IA (Claude Opus 5.5, no Claude Code em sessão na nuvem); o rodapé dos commits identifica a ferramenta

Os commits desta sessão levam o rodapé `Sessao: 2026-12-11-04`.

## Pedidos

1. > Abra uma nova sessão para decidir a D-17

## Objetivo

Decidir a D-17 do GDD v0.3, as regras da fusão de diários offline de mais de um aparelho
(R-SYNC-03), com opções, prós e contras e um exemplo numérico, e levar a decisão ao GDD e ao guia
de arquitetura.

## Contexto herdado

- O PR #4 (sessão 2026-12-11-03) foi mesclado. O ramo da sessão foi refeito a partir de
  `origin/main` em `a235d22`, como manda a regra para ramo de PR já mesclado.
- A sessão 2026-12-11-03 decidiu a D-10 como fusão de diários e criou a D-17 com quatro pontos:
  ordem dos lotes, personagem jogado em dois aparelhos, item gasto duas vezes e Level Up resolvido
  por um lote enquanto o outro usava os atributos antigos. Até a D-17, o servidor recusa o lote
  que conflita.
- Outras perguntas "(perguntar)" do painel: o lore dos Silvanos (feita nesta sessão); a D-13 e a
  CC BY-NC com marca dependem de leitura com fontes, ainda não feita.

## O que foi feito

<!-- preencher: lista objetiva das entregas, com links para os arquivos e as ADRs. Atualize a cada entrega. -->

## Em andamento

<!-- preencher: o que ainda está sendo feito. Ao encerrar, escreva "Nada." -->

## Decisões e porquês

<!-- preencher: (1) decisões da pessoa responsável: a pergunta, as opções oferecidas e a resposta com as palavras dela; (2) escolhas do agente, marcadas "(escolha do agente)", com o porquê. Decisão estrutural leva o link da ADR. -->

## Verificação

<!-- preencher: em "Verificado", o que foi conferido, como e com que resultado (comando e contagem). Em "Não verificado", o que ficou sem conferir e por quê. -->

**Verificado**

-

**Não verificado**

-

## Problemas e lições

<!-- preencher: erros, bloqueios e surpresas, com o contorno, e o que a próxima sessão deve saber. Escreva "Nenhum." se não houve. -->

## Pendências

<!-- preencher: itens "- [ ] (responsável) ..." ou "- [ ] (agente) ...". A pergunta que espera decisão leva "(perguntar)" e é feita no começo da sessão seguinte. Escreva "Nenhuma." se não houver. -->

## Como desfazer

A sessão entra no ramo principal por um commit de merge. Para desfazê-la, numa sessão nova:

```bash
git revert -m 1 <commit de merge desta sessão>
```

Isso cria um commit de reversão. Nada do histórico é apagado.

<!-- preencher: operações com efeito fora do repositório (publicar, enviar, gastar, apagar) e como reverter cada uma, ou "Nenhuma operação externa." -->
