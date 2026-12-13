# Sessão 2026-12-13-01: Retirada do casamento e da família

- **Data:** 2026-12-13
- **Situação:** aberta
- **Ramo:** `claude/confident-knuth-snqcbf`
- **Commit base:** `99a0e3670887`
- **Log anterior:** [2026-12-11-04 (fusao-de-diarios)](2026-12-11-04-fusao-de-diarios.md)
- **Participantes:** a pessoa responsável (autora do jogo) e o agente de IA Claude Code (Claude Opus 5.5)

Os commits desta sessão levam o rodapé `Sessao: 2026-12-13-01`.

## Pedidos

1. > Pensando melhor, vamos tirar a parte de casamento do jogo, pode trazer alguns problemas.

## Objetivo

Tirar do design o casamento e, por decisão da pessoa responsável, todo o sistema de família (filhos, cotas, genética mista e herança de Sorte), deixando a velhice e a morte natural, no GDD v0.5 e nos documentos que dependem dele.

## Contexto herdado

- O painel pedia revisar e mesclar o PR da sessão 2026-12-11-04: já foi mesclado (PR #5).
- As pendências "(perguntar)" do painel (leitura da Lei 15.211/2025 para a D-13 e a CC BY-NC 4.0 e marca) não foram feitas nesta sessão: o pedido é outro. Ficam no painel.
- O ramo principal chegou com a verificação `requisitos` reprovada: o PR #3 do bot de atualização subiu `lark` (1.2.2 → 1.3.1) e `mando` (0.7.1 → 0.8.2) só no `requirements-dev.txt`, sem o `uv.lock`. Ver "Problemas e lições".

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
