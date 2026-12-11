# ADR 0016: Versões fixadas e sem subida automática de versão maior

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-01](../sessoes/2026-12-11-01-fundacao-do-jogo.md)
- **Quem decidiu:** a pessoa responsável, no pedido 3 da sessão ("fixe as versões para que o bot
  de segurança não suba versões maiores (tive problemas com o postgres)"). O mecanismo (a
  verificação `versoes` e o que conta como "linha" no Go e no Godot) é proposta do agente, que a
  pessoa responsável aceitou na sessão; a resposta está no log

## Contexto

O repositório usa a atualização automática de dependências do serviço de hospedagem, que abre
um PR por semana com as versões novas. A pessoa responsável já teve problema quando um bot desses
subiu a versão maior do PostgreSQL: a versão maior muda o formato dos dados em disco e pede
migração. O jogo traz três ferramentas novas, cada uma com o seu jeito de mudar:

- **PostgreSQL:** a versão maior (18 para 19) pede migrar os dados. As versões menores trazem só
  correções.
- **Go:** a promessa de compatibilidade da linguagem segura o código, mas cada linha nova
  (1.27 para 1.28) muda a linguagem, as ferramentas e a política de suporte.
- **Godot:** cada versão da série 4 (4.7 para 4.8) traz mudanças que quebram compatibilidade,
  listadas nas notas de cada lançamento. Os números de correção (4.7.1, 4.7.2) não quebram.

Além disso, o bot cobre o Go, as imagens de contêiner, os pacotes Python e as ações da
integração contínua, mas não cobre o Godot.

## Opções consideradas

- **Desligar o bot.** Nada sobe sozinho, mas as correções de segurança também deixam de
  chegar.
- **Só configurar o bot para ignorar versão maior.** Resolve as atualizações de rotina. Um PR
  de segurança ou uma edição à mão ainda pode trocar a linha sem ninguém perceber.
- **Fixar por resumo criptográfico (digest)** as imagens. Fixa o conteúdo exato, mas o bot
  continua propondo trocas e não diz nada sobre a linha.
- **Bot sem versão maior e uma verificação que reprova a troca de linha.** O bot propõe só as
  correções. Qualquer troca de linha, venha de onde vier, reprova no PR até alguém decidir.
  Escolhida.

## Decisão

Cada versão mora num lugar só:

- **Go:** as diretivas `go` e `toolchain` de `server/go.mod`. A integração contínua instala o Go
  pela versão desse arquivo.
- **Godot:** as variáveis `GODOT_VERSAO` e `GODOT_SHA512` de `.github/workflows/deploy.yml`, que
  baixa e confere o motor. O `config/features` de `client/project.godot` diz a mesma linha.
- **PostgreSQL:** a etiqueta da imagem em `compose.yaml`.
- **Pacotes Python:** o `uv.lock`. **uv:** a variável `UV_VERSAO` dos fluxos.
  **Ações da integração contínua:** o hash do commit, com a versão no comentário.

A **linha aceita** de cada ferramenta mora em `linhas_de_versao`, em `[tool.modelo]` do
`pyproject.toml`. Para o PostgreSQL a linha é a versão maior. Para o Go e o Godot, a linha é a
série (maior e menor), porque é ela que muda a linguagem e o motor. A verificação `versoes`, de
`tools/verificar.py`, reprova quando uma versão fixada sai da linha aceita ou quando os lugares
de uma mesma ferramenta discordam.

O bot de atualização ignora as versões maiores em todos os ecossistemas
(`.github/dependabot.yml`). Ele cobre os pacotes Python, as ações, o módulo Go e as imagens do
`compose.yaml`. O Godot se atualiza à mão.

Trocar de linha é decisão da pessoa responsável, tomada numa sessão: muda-se `linhas_de_versao`
junto com as versões, e o log registra o motivo e o plano de migração.

## Consequências

- Uma correção de segurança que só exista numa linha nova não chega sozinha. Ela vira pendência
  de sessão, com a migração planejada.
- Os PRs do bot continuam pedindo uma sessão para entrar, como já dizia o comentário do
  `.github/dependabot.yml`.
- Toda ferramenta nova da pilha entra com o seu lugar de versão e a sua linha em
  `linhas_de_versao`, e a verificação `versoes` passa a conferi-la.
- O Godot não tem atualização automática: as correções da linha (4.7.x) dependem de alguém olhar
  as notas de lançamento.

## Referências

- Log da sessão [2026-12-11-01](../sessoes/2026-12-11-01-fundacao-do-jogo.md), pedido 3.
- [Referência das opções do Dependabot](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference):
  os ecossistemas `uv`, `github-actions`, `gomod` e `docker-compose` e a opção `ignore` com
  `update-types`.
- [Notas de lançamento do PostgreSQL 19](https://www.postgresql.org/docs/19/release-19.html) e
  [anúncio das versões 18.7 e anteriores](https://www.postgresql.org/about/news/postgresql-187-1712-1616-1520-and-1425-released-3442/).
- [Notas do Go 1.27](https://go.dev/doc/go1.27) e
  [Godot 4.7](https://godotengine.org/releases/4.7/).
- [ADR 0014](0014-servidor-em-go-e-cliente-em-godot.md) e
  [ADR 0015](0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md).
