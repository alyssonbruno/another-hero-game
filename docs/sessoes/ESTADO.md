# Estado do projeto

**Última atualização:** 2026-12-13, na sessão [2026-12-13-01 (retirada do casamento e da família)](2026-12-13-01-sem-casamento.md)

Este painel é o retrato de agora. O que cada sessão fez está nos [logs](README.md).

## Resumo

O repositório guarda o jogo: um RPG em turnos para Android e iOS, com servidor em Go e cliente em
Godot, que também serve de estudo de caso em aulas. O design e a arquitetura estão na versão 0.5, sem casamento e sem família (D-18),
em [`docs/design/`](../design/): as decisões de design estão tomadas, com a análise em
[`PENDENCIAS.md`](../design/PENDENCIAS.md) e os números no laboratório
[`decisoes_lab.py`](../design/simulacao/decisoes_lab.py). Restam a D-13 (provisória) e a
META-05. O código ainda é só o esqueleto: o teste de Sorte no servidor e o
projeto do cliente com o executor de testes.

## O que funciona

- As ferramentas de processo do modelo: sessões, ADRs, índices, pontes, ganchos do git, guarda de
  comandos e varredor de dados.
- Dezoito verificações do repositório, entre elas a `versoes`.
- A suíte de testes: 2634 testes passando no Linux (3 pulados, do grupo opcional `tabelas`).
- O varredor libera por pasta os termos de ficção (ADR 0023): `docs/design/` varre limpo.
- O laboratório das decisões roda com a biblioteca padrão e reproduz o `decisoes_resultados.txt`;
  os números da Sorte sem herança, no GDD v0.5, saem dele.
- O pacote `server/internal/sorte` (regra R-SOR-02), testado com o Go 1.24 desta máquina.
- O GDScript do cliente passa no `gdformat` e no `gdlint`.
- O `compose.yaml` do PostgreSQL 18 é válido.

## O que está quebrado ou não foi testado

- Os fluxos `verificar.yml` e `deploy.yml` foram conferidos só por leitura fora do serviço de
  hospedagem; o Go 1.27 e o Godot 4.7.2 não rodaram fora da integração contínua.
- A suíte de testes não rodou em Windows nem em macOS fora da integração contínua.
- Não se sabe se o bot de atualização respeita o `ignore` de versão maior nos PRs de segurança.
- A regra de proteção do ramo principal no servidor não foi confirmada.
- O equilíbrio entre raças (META-05) está reprovado no lab: 20 a 41 p.p. de diferença em duelos
  sem habilidades.
- Fatos externos das ADRs 0018, 0021 e 0022 ainda sem fonte lida (Magalu Cloud, gRPC no Godot,
  CC BY-NC e marca).
- Os sistemas de jogo ainda não têm código; a fusão de diários (GDD v0.4) foi conferida só por
  leitura e por exemplo.
- O bot de atualização pode propor de novo subidas de `lark` e `mando` que o `gdtoolkit` não
  aceita (o PR #3 quebrou a verificação `requisitos` no ramo principal; consertado nesta sessão).

## Pendências

- [ ] (responsável) Revisar e mesclar o PR #6, da sessão 2026-12-13-01.
- [ ] (responsável) Decidir se o bot de atualização ignora `lark` e `mando` enquanto o `gdtoolkit`
  os fixar (perguntar): (a) `ignore` no `.github/dependabot.yml` (recomendada); (b) fechar à mão.
- [ ] (responsável) Ligar a proteção do ramo principal no servidor, como diz
  [`proteger-o-ramo-principal.md`](../processo/proteger-o-ramo-principal.md), exigindo o resultado
  `Portão`, e anotar a data no log da sessão seguinte.
- [ ] (responsável) Especificar as habilidades de profissão (GDD, Seção 10, item 7) e medir de
  novo a META-05.
- [ ] (agente) Ler a Lei 15.211/2025 e o guia da classificação indicativa com fontes conferidas e
  levar a decisão final da D-13 à pessoa responsável (perguntar).
- [ ] (agente) Conferir se a CC BY-NC 4.0 cobre direitos de marca (ADR 0022) (perguntar).
- [ ] (agente) Antes do cliente de rede, conferir um cliente gRPC para o Godot (ADR 0021).
- [ ] (agente) Conferir os serviços da Magalu Cloud (ADR 0018).

## Decisões

As decisões estão no [índice das ADRs](../adr/README.md). Só as de status `Aceita` valem. Hoje as
23 estão aceitas; as sete últimas (0017 a 0023) decidem o simulador duplo, a hospedagem portável
entre AWS e Magalu Cloud, a geração de arte e som no desenvolvimento, o áudio no GCP, o gRPC com
protobuf, a licença CC BY-NC 4.0 dos assets e a liberação dos termos de ficção no varredor. As
decisões de design do jogo estão no GDD v0.5, Seção 11.
