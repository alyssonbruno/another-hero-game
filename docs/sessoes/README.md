# Sessões de trabalho

Todo trabalho neste repositório acontece em **sessões**. Cada sessão é um período com começo,
objetivo e fim, identificado por `AAAA-MM-DD-NN` (a data e o número da sessão no dia).

| Documento | Papel | Quando muda |
|---|---|---|
| **Log** (`AAAA-MM-DD-NN-tema.md`) | O diário: o que foi pedido, o que a sessão fez, por quê e o que ficou pendente | Escrito durante a sessão. Depois do merge, não se reescreve |
| **[ESTADO.md](ESTADO.md)** | O painel: onde o projeto está agora | Reescrito ao fim de cada sessão |

- **As regras** estão na [ADR 0002](../adr/0002-trabalhar-em-sessoes-com-log-e-painel-de-estado.md).
- **Como abrir, registrar e encerrar** está na skill [`sessao`](../../.agents/skills/sessao/SKILL.md).
- **O modelo** de um log novo é o [`template.md`](template.md).

A tabela abaixo é gerada. Não a edite: rode `uv run python tools/indices.py`.

<!-- indice:inicio -->

| Sessão | Tema | Situação |
|--------|------|----------|
| [2026-12-02-01](2026-12-02-01-fundacao-do-modelo.md) | Fundação do modelo | encerrada |
| [2026-12-03-01](2026-12-03-01-ajustes-da-integracao.md) | Ajustes da integração contínua | encerrada |
| [2026-12-11-01](2026-12-11-01-fundacao-do-jogo.md) | Fundação do projeto do jogo | encerrada |
| [2026-12-11-02](2026-12-11-02-conflito-com-o-ramo-principal.md) | Conflito do PR da fundação com o ramo principal | encerrada |
| [2026-12-11-03](2026-12-11-03-pendencias-do-gdd.md) | Pendências do GDD v0.2 e da arquitetura | encerrada |
| [2026-12-11-04](2026-12-11-04-fusao-de-diarios.md) | D-17: regras da fusão de diários | encerrada |
| [2026-12-13-01](2026-12-13-01-sem-casamento.md) | Retirada do casamento e da família | encerrada |

<!-- indice:fim -->
