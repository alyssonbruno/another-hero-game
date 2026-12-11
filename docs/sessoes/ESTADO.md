# Estado do projeto

**Última atualização:** 2026-12-11, na sessão [2026-12-11-02 (conflito do PR da fundação com o ramo principal)](2026-12-11-02-conflito-com-o-ramo-principal.md)

Este painel é o retrato de agora. O que cada sessão fez está nos [logs](README.md).

## Resumo

O repositório guarda o jogo: um RPG em turnos para Android e iOS, com servidor em Go e cliente em
Godot, que também serve de estudo de caso em aulas. O design e a arquitetura estão na versão 0.2,
em [`docs/design/`](../design/), com as regras reprovadas na simulação marcadas e as decisões
pendentes listadas. O código ainda é só o esqueleto: o teste de Sorte no servidor e o projeto do
cliente com o executor de testes. O processo de trabalho veio do modelo de repositório e continua
valendo.

## O que funciona

- As ferramentas de processo do modelo: sessões, ADRs, índices, pontes, ganchos do git, guarda de
  comandos e varredor de dados.
- Dezoito verificações do repositório, entre elas a `versoes`, que reprova a troca de linha do Go,
  do Godot e do PostgreSQL.
- A suíte de testes: 2636 testes passando no Linux.
- O pacote `server/internal/sorte` (regra R-SOR-02), testado com o Go 1.24 desta máquina.
- O GDScript do cliente passa no `gdformat` e no `gdlint`.
- O `compose.yaml` do PostgreSQL 18 é válido.

## O que está quebrado ou não foi testado

- Os fluxos `verificar.yml` e `deploy.yml` foram conferidos só por leitura. Nenhum rodou ainda no
  serviço de hospedagem.
- O Go 1.27 e o Godot 4.7.2 não rodaram fora da integração contínua: o executor de testes do
  cliente e a importação do projeto nunca rodaram.
- A suíte de testes não rodou em Windows nem em macOS fora da integração contínua.
- Não se sabe se o bot de atualização respeita o `ignore` de versão maior nos PRs de segurança. A
  verificação `versoes` cobre o Go, o Godot e o PostgreSQL, mas não os pacotes Python nem as
  ações.
- A regra de proteção do ramo principal no servidor não foi confirmada: o PR #1, do bot, foi
  mesclado com a integração contínua reprovada.
- O varredor de dados acusa indícios nos documentos de design (raças e genética do jogo) a cada
  edição.
- Os sistemas de jogo ainda não têm código, e o GDD tem lacunas para o lançamento (Seção 10).

## Pendências

- [ ] (responsável) Ligar a proteção do ramo principal no servidor, como diz
  [`proteger-o-ramo-principal.md`](../processo/proteger-o-ramo-principal.md), exigindo o resultado
  `Portão`, e anotar a data no log da sessão seguinte.
- [ ] (responsável) Conferir a integração contínua do PR #2 (sessões 2026-12-11-01 e 2026-12-11-02),
  rodar o fluxo `Deploy` à mão no ramo dele e mesclá-lo. O ramo principal está vermelho até esse
  merge: o PR do bot deixou o `uv.lock` e os requisitos discordando.
- [ ] (responsável) Decidir D-01 (longevidade e morte), D-02 (escala de dano e HP) e as metas da
  Seção 8.6 do [GDD](../design/GDD.md) (perguntar).
- [ ] (responsável) Decidir as dúvidas A1 a A5 do [guia de arquitetura](../design/ARQUITETURA.md),
  que traz as recomendações (perguntar).
- [ ] (responsável) Decidir as outras decisões pendentes do GDD, D-04 a D-16, com prioridade para
  D-13 (público e classificação indicativa), D-14 (licença de assets e marca) e D-16
  (monetização) (perguntar).
- [ ] (responsável) Decidir se os documentos de design ganham uma liberação permanente no varredor
  de dados ou se seguem liberados a cada commit (perguntar).

## Decisões

As decisões estão no [índice das ADRs](../adr/README.md). Só as de status `Aceita` valem. Hoje as
dezesseis estão aceitas; as três últimas (0014 a 0016) definem a pilha, a divisão das verificações
entre o PR e o deploy e as versões fixadas.
