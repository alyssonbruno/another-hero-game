# Registros de decisão (ADRs)

Cada arquivo desta pasta registra **uma** decisão estrutural: o contexto, as opções, o que se
escolheu, as consequências e as referências. Para saber o que vale hoje, leia as de status
`Aceita`.

- **As regras** (três status, a nova substitui a antiga por inteiro, ADR aceita não se edita) estão
  na [ADR 0001](0001-registrar-decisoes-com-adrs.md).
- **Como criar, aceitar e substituir** está na skill [`adr`](../../.agents/skills/adr/SKILL.md).
- **O modelo** de uma ADR nova é o [`template.md`](template.md).

A tabela abaixo é gerada. Não a edite: rode `uv run python tools/indices.py`.

<!-- indice:inicio -->

| Nº | Decisão | Status | Data |
|----|---------|--------|------|
| 0001 | [Registrar decisões com ADRs](0001-registrar-decisoes-com-adrs.md) | Aceita | 2026-12-02 |
| 0002 | [Trabalhar em sessões com log e painel de estado](0002-trabalhar-em-sessoes-com-log-e-painel-de-estado.md) | Aceita | 2026-12-02 |
| 0003 | [Instruções no AGENTS.md e skills em pasta neutra](0003-instrucoes-no-agents-md-e-skills-em-pasta-neutra.md) | Aceita | 2026-12-02 |
| 0004 | [Um ramo por sessão e só o ramo principal protegido](0004-um-ramo-por-sessao-e-so-o-ramo-principal-protegido.md) | Aceita | 2026-12-02 |
| 0005 | [Commits convencionais com rodapé de sessão](0005-commits-convencionais-com-rodape-de-sessao.md) | Aceita | 2026-12-02 |
| 0006 | [Ambiente Python gerenciado pelo uv](0006-ambiente-python-gerenciado-pelo-uv.md) | Aceita | 2026-12-02 |
| 0007 | [Só dependências de licença permissiva](0007-so-dependencias-de-licenca-permissiva.md) | Aceita | 2026-12-02 |
| 0008 | [PDF com pypdf e reportlab](0008-pdf-com-pypdf-e-reportlab.md) | Aceita | 2026-12-02 |
| 0009 | [Guard rails em camadas](0009-guard-rails-em-camadas.md) | Aceita | 2026-12-02 |
| 0010 | [Licenças do modelo: MIT e CC BY](0010-licencas-do-modelo-mit-e-cc-by.md) | Aceita | 2026-12-02 |
| 0011 | [Pontes para ferramentas por script neutro](0011-pontes-para-ferramentas-por-script-neutro.md) | Aceita | 2026-12-02 |
| 0012 | [Contornos para trabalhar sem o uv e sem terminal](0012-contornos-para-trabalhar-sem-o-uv-e-sem-terminal.md) | Aceita | 2026-12-02 |
| 0013 | [Barrar dado protegido antes do serviço de IA e do git](0013-barrar-dado-protegido-antes-do-servico-de-ia-e-do-git.md) | Aceita | 2026-12-03 |
| 0014 | [Servidor em Go e cliente em Godot](0014-servidor-em-go-e-cliente-em-godot.md) | Aceita | 2026-12-11 |
| 0015 | [Verificações leves no PR e pesadas no deploy](0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md) | Aceita | 2026-12-11 |
| 0016 | [Versões fixadas e sem subida automática de versão maior](0016-versoes-fixadas-e-sem-subida-automatica-de-versao-maior.md) | Aceita | 2026-12-11 |
| 0017 | [Simulador duplo em GDScript e Go com vetores-ouro](0017-simulador-duplo-em-gdscript-e-go-com-vetores-ouro.md) | Aceita | 2026-12-11 |
| 0018 | [Hospedagem portável entre AWS e Magalu Cloud](0018-hospedagem-portavel-entre-aws-e-magalu-cloud.md) | Aceita | 2026-12-11 |
| 0019 | [Arte e som gerados no desenvolvimento com curadoria](0019-arte-e-som-gerados-no-desenvolvimento-com-curadoria.md) | Aceita | 2026-12-11 |
| 0020 | [Áudio gerado no GCP](0020-audio-gerado-no-gcp.md) | Aceita | 2026-12-11 |
| 0021 | [Comunicação por gRPC com protobuf](0021-comunicacao-por-grpc-com-protobuf.md) | Aceita | 2026-12-11 |
| 0022 | [Assets, nome e marca sob CC BY-NC 4.0](0022-assets-nome-e-marca-sob-cc-by-nc-4-0.md) | Aceita | 2026-12-11 |
| 0023 | [Liberar termos de ficção em docs/design no varredor](0023-liberar-termos-de-ficcao-em-docs-design-no-varredor.md) | Proposta | 2026-12-11 |

<!-- indice:fim -->
