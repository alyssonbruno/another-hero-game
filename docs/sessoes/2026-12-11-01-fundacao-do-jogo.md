# Sessão 2026-12-11-01: Fundação do projeto do jogo

- **Data:** 2026-12-11
- **Situação:** aberta
- **Ramo:** `sessao/2026-12-11-01-fundacao-do-jogo`
- **Commit base:** `71fb312ef1e1`
- **Log anterior:** [2026-12-03-01 (ajustes-da-integracao)](2026-12-03-01-ajustes-da-integracao.md)
- **Participantes:** a pessoa responsável e um agente de IA (Claude Opus 5.5, numa conversa do Claude com acesso ao repositório); o rodapé dos commits identifica a ferramenta

Os commits desta sessão levam o rodapé `Sessao: 2026-12-11-01`.

## Pedidos

Os pedidos 1 e 2 vieram na mesma conversa, antes da abertura desta sessão, junto com dois
arquivos anexados (o GDD e o guia de arquitetura do jogo, versão 0.1). O trabalho que eles pediram
está registrado aqui porque é a base desta sessão.

1. > Revise esse projeto. A minha ideia é um jogo que vou lançar em Android e iOS, que seja
   > utilizado para aulas de Game Design e desenvolvimento de jogos com agentes de IA.
2. > A parte de agente de IA pode deixar separado, vou usar meu modelo de trabalho já definido.
3. > Vamos usar o repositório `another-hero-game`. Coloque sua versão do GDD e da Arquitetura e
   > inclua na Ata suas anotações. Esta será a sessão inicial do repositório (as outras vieram do
   > modelo). Adapte o repositório também para: manter as verificações pesadas no deploy; manter
   > no ci a verificação de consistência do código e da estrutura das sessões; ajuste para as
   > linguagens Go e Godot e fixe as versões para que o bot de segurança não suba versões maiores
   > (tive problemas com o postgres).

## Objetivo

Começar o projeto do jogo neste repositório: trazer o GDD e o guia de arquitetura revisados
(versão 0.2), registrar aqui as anotações da revisão e preparar o repositório para Go e Godot, com
as verificações leves na integração contínua dos PRs, as pesadas no fluxo de deploy e as versões
das ferramentas fixadas contra subida automática de versão maior.

## Contexto herdado

- As sessões 2026-12-02-01 e 2026-12-03-01 vieram do modelo de repositório. Esta é a primeira
  sessão do projeto do jogo.
- O painel pedia à pessoa responsável "revisar e mesclar o PR das sessões 2026-12-02-01 e
  2026-12-03-01". O ramo principal já traz as duas sessões no commit inicial (`71fb312`), então a
  pendência deixou de existir e sai do painel.
- O painel também pede para ligar a proteção do ramo principal no servidor. Não há como conferir
  daqui se ela foi ligada: a pendência continua.
- Antes de agir, o teste `tests/test_ci.py::test_o_repositorio_e_baixado_sem_guardar_a_credencial`
  já falhava no ramo principal (2593 passaram, 1 falhou): ele espera o hash `d23441a…` da ação
  `actions/checkout`, e o fluxo usa `3d3c42e…`, que é o da versão `v7.0.1` (conferido com
  `git ls-remote --tags https://github.com/actions/checkout`). O teste está velho, não o fluxo.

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
