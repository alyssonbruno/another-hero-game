# Sessão 2026-12-11-03: Pendências do GDD v0.2 e da arquitetura

- **Data:** 2026-12-11
- **Situação:** aberta
- **Ramo:** `claude/zen-hamilton-ezyxij`
- **Commit base:** `190926422ca3`
- **Log anterior:** [2026-12-11-02 (conflito-com-o-ramo-principal)](2026-12-11-02-conflito-com-o-ramo-principal.md)
- **Participantes:** a pessoa responsável e um agente de IA (Claude Opus 5.5, no Claude Code em sessão na nuvem); o rodapé dos commits identifica a ferramenta

Os commits desta sessão levam o rodapé `Sessao: 2026-12-11-03`.

## Pedidos

1. > Abra uma nova sessão. Vamos resolver as pendências apontadas no GDD v0.2, me apresente cada
   > pendência e as recomendações possíveis, com prós e contras. Sugira os cálculos sempre com
   > base na didática da implementação.

## Objetivo

Apresentar cada decisão pendente do GDD v0.2 (D-01, D-02, D-04 a D-16 e as metas da Seção 8.6) e
do guia de arquitetura (A1 a A5), com opções, prós e contras e cálculos na forma inteira da
implementação, medidos por simulação; registrar as respostas da pessoa responsável e levá-las ao
GDD.

## Contexto herdado

- O PR #2 (sessões 2026-12-11-01 e 2026-12-11-02) foi mesclado: o ramo da sessão partiu de
  `origin/main` em `190926422ca3`, sem diferença.
- O painel deixou como "(perguntar)": D-01, D-02 e as metas da Seção 8.6; A1 a A5; D-04 a D-16;
  e a liberação permanente dos documentos de design no varredor de dados. Esta sessão trata de
  todas.
- O varredor acusou 9 indícios em `docs/design/` (GDD: linhas 67, 98, 141, 143, 183, 191, 360,
  375; guia de arquitetura: linha 52), da categoria sensível (origem racial e dado genético), os
  mesmos da sessão 2026-12-11-01. Os arquivos só foram lidos depois da liberação (ver
  "Decisões e porquês").
- Seguem abertas e fora desta sessão: a proteção do ramo principal no servidor.

## O que foi feito

<!-- preencher: lista objetiva das entregas, com links para os arquivos e as ADRs. Atualize a cada entrega. -->

## Em andamento

<!-- preencher: o que ainda está sendo feito. Ao encerrar, escreva "Nada." -->

## Decisões e porquês

**Decisões da pessoa responsável**

1. Indícios do varredor em `docs/design/`: pergunta "O varredor de dados acusa 9 indícios em
   docs/design/GDD.md […] e em docs/design/ARQUITETURA.md […]. Posso ler os dois arquivos?",
   com as opções "Liberar nesta sessão" (recomendada), "Liberar de vez docs/design" e "Quero
   conferir antes". Resposta: "Liberar de vez docs/design".
2. Escopo: pergunta "O que entra nesta sessão?", com as opções "Só o GDD" (recomendada) e "GDD e
   arquitetura". Resposta: "GDD e arquitetura".

**Escolhas do agente**

- Abrir a sessão no ramo imposto pelo ambiente (`--ramo-atual`) (escolha do agente): o ambiente
  só deixa enviar para `claude/zen-hamilton-ezyxij`.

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
