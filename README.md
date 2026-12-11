# Another Hero Game

Um RPG em turnos para Android e iOS, em 2D, com exploração livre num mapa e lutas táticas. O jogo
funciona offline e sincroniza com um servidor autoritativo, que confere cada luta e guarda os
atributos secretos. Ele também é estudo de caso para aulas de Game Design e de desenvolvimento de
jogos: as regras, as fórmulas e as decisões ficam escritas e testadas neste repositório.

| Parte | Onde | Documento |
|---|---|---|
| Design do jogo (regras, fórmulas, metas de balanceamento) | [`docs/design/`](docs/design/) | [`GDD.md`](docs/design/GDD.md) |
| Arquitetura (cliente, servidor, sincronização, lojas) | [`docs/design/`](docs/design/) | [`ARQUITETURA.md`](docs/design/ARQUITETURA.md) |
| Servidor, em Go | [`server/`](server/) | [ADR 0014](docs/adr/0014-servidor-em-go-e-cliente-em-godot.md) |
| Cliente, em Godot (GDScript) | [`client/`](client/) | [ADR 0014](docs/adr/0014-servidor-em-go-e-cliente-em-godot.md) |

As versões de Go, Godot e PostgreSQL ficam fixadas, e o bot de atualização não sobe versão maior
([ADR 0016](docs/adr/0016-versoes-fixadas-e-sem-subida-automatica-de-versao-maior.md)).

## O processo de trabalho

O repositório nasceu de um modelo para trabalhar com agentes de IA: instruções curtas,
procedimentos escritos, decisões registradas, logs de sessão, testes e guard rails (as proteções
contra acidente). Nada aqui depende de uma ferramenta de IA específica. As instruções e as skills
(procedimentos escritos, um por pasta) seguem formatos abertos, e um script cria a ponte para a
ferramenta que você usa.

### O que ele resolve

O agente não se lembra da sessão anterior. O que não foi gravado no repositório se perde. O
modelo responde com quatro peças:

- **Instruções num lugar só.** O [`AGENTS.md`](AGENTS.md) é a porta de entrada do agente. Ele é
  curto e aponta onde cada regra mora.
- **Procedimentos escritos.** Cada skill ensina uma tarefa passo a passo.
- **Memória no repositório.** Cada decisão estrutural vira uma ADR (registro de decisão). Cada
  sessão deixa um log e atualiza o painel de estado.
- **Proteções em camadas.** Os ganchos do git (programas que o git roda antes de cada commit e
  de cada envio), as verificações, os testes e a regra do ramo principal param o erro antes que
  ele chegue ao ramo principal.

### O que vem dentro

```text
server/                      o servidor do jogo, em Go
client/                      o cliente do jogo, em Godot
docs/design/                 GDD, guia de arquitetura e simulação de balanceamento
compose.yaml                 PostgreSQL para o desenvolvimento local
AGENTS.md                    instruções para o agente: a porta de entrada
.agents/skills/              skills: um procedimento por pasta
docs/adr/                    ADRs: as decisões estruturais, com índice
docs/sessoes/                logs de sessão, painel de estado (ESTADO.md) e índice
docs/processo/               guard rails, proteção do ramo principal, contornos e adoção
tools/                       ferramentas de sessão, de ADR, de índice, de verificação e de proteção
tools/excecoes/              exceções das verificações, cada uma com o motivo
tests/                       testes das ferramentas e da própria estrutura
.github/                     integração contínua (PR e deploy), modelo de pull request (PR) e
                             atualização de dependências
pyproject.toml e uv.lock     dependências e os valores que as ferramentas leem
requirements*.txt            as mesmas versões, para quem não tem o uv
CREDITOS.md                  autores das ideias e dos programas usados
LICENSE e LICENSE-TEXTOS.md  licença do código e licença dos textos
```

A integração contínua roda, a cada PR, o lint (Python, Go e GDScript) e as verificações da
estrutura numa máquina limpa do serviço de hospedagem. Os testes, em três sistemas, e os do
servidor e do cliente rodam no fluxo de deploy
([ADR 0015](docs/adr/0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md)).

As skills cobrem o processo de trabalho, o ambiente Python, a leitura e a geração de PDF, a
proteção de dados pessoais, sensíveis e sigilosos, a pesquisa e a escrita. A tabela completa
está no [`AGENTS.md`](AGENTS.md).

## Requisitos

- **git**, para o histórico, os ramos e os ganchos.
- **uv**, para o ambiente Python. Ele instala a versão do Python que o repositório pede e as
  dependências travadas no `uv.lock`. A skill `uv` diz
  [como instalar](.agents/skills/uv/references/comandos.md).
- **Go**, na versão de [`server/go.mod`](server/go.mod), para o servidor.
- **Godot**, na versão de `GODOT_VERSAO`, em
  [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml), para o cliente. Exportar para
  iOS pede macOS com Xcode.
- **Podman** (ou Docker), para o banco de dados local de [`compose.yaml`](compose.yaml).

Sem o uv ou sem terminal, siga [`docs/processo/contornos.md`](docs/processo/contornos.md).

### Primeiros passos

Rode da raiz do repositório:

```bash
uv sync                             # cria o ambiente em .venv, com as versões do uv.lock
uv run python tools/ganchos.py instalar   # liga os ganchos do git nesta cópia
uv run pytest                       # roda os testes
uv run python tools/verificar.py    # roda as verificações do repositório
(cd server && go test ./...)        # testes do servidor
podman compose up -d                # banco de dados local (ou: docker compose up -d)
```

Os dois últimos comandos devem terminar sem reprovação. Se a sua ferramenta de IA não lê o
`AGENTS.md` ou a pasta `.agents/skills/`, crie as pontes com `tools/pontes.py`, como mostra o
[guia de adoção](docs/processo/adotar-o-modelo.md).

### Como é uma sessão

Todo trabalho acontece em sessões, cada uma com começo, objetivo e fim:

1. **Ler.** O agente lê o [painel de estado](docs/sessoes/ESTADO.md), o último log e o
   [índice das ADRs](docs/adr/README.md).
2. **Abrir.** `uv run python tools/sessao.py abrir <tema>` cria o ramo e o log da sessão.
3. **Trabalhar.** A cada entrega pequena: commit, log atualizado, ramo enviado e PR em rascunho.
   O que cabe a você decidir chega como pergunta, com opções.
4. **Encerrar.** `uv run python tools/sessao.py encerrar` confere o log, o painel, os testes e as
   verificações, e lista o que falta.
5. **Mesclar.** Você revisa o PR e mescla. O agente nunca mescla.

O passo a passo está na skill [`sessao`](.agents/skills/sessao/SKILL.md). As regras estão na
[ADR 0002](docs/adr/0002-trabalhar-em-sessoes-com-log-e-painel-de-estado.md) e na
[ADR 0004](docs/adr/0004-um-ramo-por-sessao-e-so-o-ramo-principal-protegido.md). O que o agente
pode e o que não pode fazer está em [`docs/processo/guard-rails.md`](docs/processo/guard-rails.md).

### Como adotar o modelo

Para usar o modelo num repositório seu, siga
[`docs/processo/adotar-o-modelo.md`](docs/processo/adotar-o-modelo.md). A adoção é a primeira
sessão do repositório novo. O guia diz como criá-lo, o que fica do modelo e o que essa sessão
muda.

## Créditos e licença

- As ideias e os formatos usados aqui têm autores. Eles estão no [`CREDITOS.md`](CREDITOS.md),
  que também diz como citar este modelo.
- O código está sob a licença MIT ([`LICENSE`](LICENSE)). Os textos estão sob a licença
  CC BY 4.0 ([`LICENSE-TEXTOS.md`](LICENSE-TEXTOS.md)). O porquê das duas está na
  [ADR 0010](docs/adr/0010-licencas-do-modelo-mit-e-cc-by.md).

## Como este repositório é feito

Os arquivos foram escritos por agentes de IA, em sessões de trabalho como as descritas acima. O
autor fez os pedidos, definiu as condições, decidiu o que os agentes perguntaram e revisa cada
sessão antes de mesclar. Ele responde pelo resultado. O que cada sessão conferiu e o que deixou
sem conferir está no log dela, em [`docs/sessoes/`](docs/sessoes/README.md).
