# Sessão 2026-12-11-01: Fundação do projeto do jogo

- **Data:** 2026-12-11
- **Situação:** encerrada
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

- Revisão do GDD e do guia de arquitetura, versão 0.1 (pedidos 1 e 2). As anotações estão
  logo abaixo, em "Anotações da revisão".
- [`docs/design/GDD.md`](../design/GDD.md), versão 0.2: IDs de regra (`R-XXX-nn`), fórmulas na
  forma inteira (Seção 8.0), regras reprovadas na simulação marcadas, metas de balanceamento
  (8.6), segurança social e lojas (9), sistemas a especificar (10) e 15 decisões pendentes (11).
  Nenhuma regra do autor foi apagada.
- [`docs/design/ARQUITETURA.md`](../design/ARQUITETURA.md), versão 0.2: fatos de tecnologia
  conferidos, antifraude, determinismo entre Godot e Go, modelo de dados, licenças, lista para as
  lojas e recomendações para as dúvidas A1 a A5, que continuam abertas.
- [`docs/design/simulacao/balance_lab.py`](../design/simulacao/balance_lab.py) e
  [`resultados.txt`](../design/simulacao/resultados.txt): a simulação de Monte Carlo que sustenta
  os números da revisão (20.000 vidas por cenário, semente 42).
- [ADR 0014](../adr/0014-servidor-em-go-e-cliente-em-godot.md) (servidor em Go em `server/`,
  cliente em Godot em `client/`), [ADR 0015](../adr/0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md)
  (verificações leves no PR, pesadas no deploy) e
  [ADR 0016](../adr/0016-versoes-fixadas-e-sem-subida-automatica-de-versao-maior.md) (versões
  fixadas, sem subida automática de versão maior). As três foram aceitas.
- Esqueleto do servidor: `server/go.mod` (Go 1.27, toolchain 1.27.5) e o pacote
  `server/internal/sorte`, com o teste de Sorte em milésimos (regra R-SOR-02) e 14 casos de teste,
  entre eles o limiar que o ponto flutuante erra.
- Esqueleto do cliente: `client/project.godot` (linha 4.7, renderizador de celular),
  `client/testes/executar_testes.gd` (executor de testes sem tela) e `client/testes/test_projeto.gd`.
- `compose.yaml`: PostgreSQL 18.7 para o desenvolvimento local, só na própria máquina.
- Integração contínua dividida (ADR 0015): `.github/workflows/verificar.yml` ficou com o leve
  (ruff, gofmt, go vet, go build, gdformat, gdlint, todas as verificações e o processo sem o uv);
  o novo `.github/workflows/deploy.yml` recebeu o pesado (pytest em três sistemas, testes sem o uv,
  `go test -race` e o Godot 4.7.2 conferido pelo SHA-512).
- `.github/dependabot.yml`: cobre também o Go e o `compose.yaml`, e ignora versão maior em todos
  os ecossistemas.
- Verificação nova `versoes` (`tools/verificacoes/versoes.py`), com 22 testes em
  `tests/test_verificacoes_versoes.py`, e o campo `linhas_de_versao` no `pyproject.toml`.
- `tests/test_ci.py` reescrito para os dois fluxos. O teste do hash do checkout, que já falhava,
  passou a conferir que cada ação tem um hash só nos dois fluxos.
- gdtoolkit no grupo de desenvolvimento (`pyproject.toml`, `uv.lock`, `requirements-dev.txt`).
- Documentos ajustados aos dois fluxos e à pilha: `README.md`, `AGENTS.md` (mapa, onde ler e
  comandos), `CREDITOS.md` (Go, Godot, PostgreSQL, gdtoolkit e dependências),
  `docs/processo/guard-rails.md` (camada 5), `docs/processo/contornos.md` e a skill `uv`.
- `.gitignore`, `.gitattributes` e `.editorconfig` cobrem Go, Godot e áudio.

### Anotações da revisão (pedidos 1 e 2)

A revisão leu os dois documentos da versão 0.1, testou as regras numa simulação de Monte Carlo e
conferiu as tecnologias e as exigências das lojas em fontes atuais (lista no fim desta seção). O
fluxo de trabalho com agentes ficou fora, a pedido (pedido 2). As correções estão na versão 0.2
dos dois documentos.

**O que está bom e foi mantido.** A fronteira entre o combate determinístico (sem sorteio no
cliente) e os sorteios só no servidor; o arquétipo fixo offline com a individualização no Baú de
Sincronização; a mitigação hiperbólica `ATQ/(ATQ+RES)`; a ponderação da Maestria (o exemplo do
Grão-Mestre confere: pesos 0,2, 2, 3 e 4, com 2,17% de chance de 0 e 43,48% de +3); a matriz das
raças (as quatro têm um teto 3, quatro tetos 2 e três tetos 1); e a separação entre `config/mock`
e `config/official`.

**Achados críticos de design, com os números da simulação:**

1. **A VIT acumula funções e cria imortalidade por raça.** Com teto 2, a VIT cresce em média 1
   por nível, e na velhice (perto do nível 105) já passou de 100, o que zera o risco de morte para
   sempre. Com teto 1, cresce 0,5 por nível, e na velhice (perto do 55) vale perto de 28, o que dá
   72% de morte por nível.

   | Cenário | Imortais | Níveis vividos na velhice (mortais) |
   |---|---|---|
   | Teto VIT 1, VIT fora do foco | 0% | 1,43 |
   | Teto VIT 2, VIT fora do foco | 73,0% (a partir do nível 118 em média) | 3,63 |
   | Teto VIT 1, Soldado ou Druida Grão-Mestre | 36,3% | 4,18 |
   | Teto VIT 2, Soldado ou Druida Grão-Mestre | 100% | — |

   Efeitos: escolha de raça dominante, slots que nunca se liberam (o ciclo das gerações trava),
   Sorte 0,90 só para imortais (0,005% dos mortais de teto 1 chegam lá) e os Silvanos, raça
   longeva por tradição, vivendo menos. Opções no GDD, decisão D-01.
2. **O tempo para matar cresce sem limite.** O dano nunca passa do `PoderBase`, e o HP cresce
   com a VIT. Com o ataque básico e FOR igual a RES, derrubar um alvo de mesmo nível leva 6 a 7
   golpes no nível 1, 55 a 105 no nível 50 e 105 a 205 no nível 100. Decisão D-02.
3. **Decimais numa regra que exige inteiros.** Em ponto flutuante, `(1 − 0.7) ≤ 0.3` é falso,
   porque `1 − 0.7` vale `0.30000000000000004`: quem está no limiar perde o item. Corrigido com a
   forma inteira (Seção 8.0 do GDD) e com a ordem das operações (multiplicar antes de dividir).
4. **A Sorte é um limiar.** A chance de drop é `Pr[P_ind ≥ 1000 − Sorte]`: quem controla a
   raridade é a distribuição de `P_ind`, ainda não definida (D-06). Item com `P_ind` abaixo de
   100‰ nunca cai para ninguém. Tabela oculta protege a surpresa, não a segurança: a segurança
   vem da autoridade do servidor.

**Família e genética.** A simulação dá 9 a 29 cotas de filho na vida: o recurso escasso são os 9
slots e os parceiros de outras contas, não as cotas. Com VIT de 1 no nível 10, a velhice começa
no próprio nível 10 e o personagem não tem cota (0,15% dos de teto 1; D-09). A herança dos tetos
é sempre possível: cada pai tem quatro tetos 2 e três tetos 1, então os tetos comuns nunca passam
disso e as vagas restantes somam exatamente o que falta (prova no GDD, R-GEN-05). Faltam as regras
sociais do casamento, a proteção contra o casamento consigo mesmo por conta secundária e o
destino da genealogia quando uma conta é excluída (D-08).

**Combate.** No nível 1, com VEL 1, um turno leva 1.000 ticks: a barra deve andar por eventos,
com o mesmo resultado. Faltava dizer o que acontece com VEL de 1.000 ou mais e se o acumulador de
esquiva é um por defensor (D-04).

**Arquitetura.** A re-simulação prova que a luta é coerente, não que o encontro existiu, nem o
tempo gasto, nem a ordem entre dois aparelhos. Propostas: semente de encontros emitida pelo
servidor, janela medida pelo relógio do servidor, orçamento de tempo, uma janela offline por conta,
lote atômico e idempotente e `sim_version` em cada luta (R-SYNC-03 a 07). O HMAC assinado no
cliente não protege nada num app de código aberto: só valem tokens assinados pelo servidor. Na
ordem de iteração, o `map` do Go é aleatório de propósito, e o `Dictionary` do Godot não: o mesmo
laço funciona no cliente e quebra no servidor. Cloud Run com SQLite não funciona (disco efêmero).

**Fatos conferidos sobre a pilha.** O Nano Banana 3 saiu em 08/12/2026, com fundo transparente e
camadas, na API v1beta e ainda sem preço publicado. O Lyria 3.5 existe em prévia na Gemini API; no
Vertex AI, a documentação lista o Lyria 3 e o Lyria 3 Pro. A saída é MP3, que estraga loops
(gerar mais longo, recortar e exportar em OGG). Os pesos do AudioGen são CC-BY-NC 4.0 e não servem
a um jogo vendido; o Stable Audio Open Small permite uso comercial abaixo de US$ 1 milhão de
receita anual. O Godot estável é a linha 4.7 (4.7.2); a 4.8 estava em release candidate.

**Lojas e lei (informativo, não é parecer jurídico).** A Apple exige exclusão de conta dentro do
app (5.1.1(v)) e, para conteúdo de usuário (nomes, anúncios, pedidos de casamento), filtro,
denúncia e bloqueio (1.2). A Google Play exige mirar o Android 16 (API 36) desde 31/08/2026. O
ECA Digital (Lei 15.211/2025), em vigor desde 17/03/2026, veda caixas de recompensa em jogos de
acesso provável por menores; a definição legal envolve pagamento, então o Baú gratuito
provavelmente não se enquadra, mas nada aleatório pode ser vendido (R-SOC-04). O código é MIT, e
arte, áudio, nome e marca precisam de licença própria (D-14).

**Lacunas para um jogo comercial.** Curva de XP, economia (moeda, fontes e drenos), itens,
bestiário, ofícios, monetização, onboarding e telemetria (backlog na Seção 10 do GDD).

**Fontes consultadas** (dezembro de 2026):

- [Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)
  e [recursos na API](https://flaviocopes.com/nano-banana-3/);
- [Lyria 3.5 na Gemini API](https://ai.google.dev/gemini-api/docs/models/lyria-3.5) e
  [Lyria 3 no Vertex AI](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/lyria/lyria-3);
- [Godot 4.7](https://godotengine.org/releases/4.7/) e
  [Godot 4.8 RC 3](https://godotengine.org/article/release-candidate-godot-4-8-rc-3);
- [licença dos pesos do AudioGen](https://huggingface.co/spaces/facebook/MusicGen/raw/5325fcc37771a4fe5fc34a557e23b4988718602d/README.md)
  e [Stable Audio Open Small](https://stability.ai/news/stability-ai-and-arm-release-stable-audio-open-small-enabling-real-world-deployment-for-on-device-audio-control);
- [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) e
  [5.1.1(v)](https://developer.apple.com/help/app-review/guideline-reference/5-1-1-account-deletion);
- [nível de API da Google Play](https://support.google.com/googleplay/android-developer/answer/11926878?hl=en);
- [ECA Digital, nota técnica do MJSP](https://www.gov.br/mj/pt-br/assuntos/noticias-1/mjsp-pede-a-anpd-que-monitore-jogos-eletronicos-com-caixas-de-recompensa-que-nao-implementaram-verificacao-de-idade/NotaTcnican55.pdf)
  e [Agência Gov](https://agenciagov.ebc.com.br/noticias/202608/eca-digital-conheca-as-regras-de-protecao-de-criancas-e-adolescentes-no-ambiente-online);
- [PostgreSQL 19](https://www.postgresql.org/docs/19/release-19.html),
  [PostgreSQL 18.7](https://www.postgresql.org/about/news/postgresql-187-1712-1616-1520-and-1425-released-3442/)
  e [Go 1.27](https://go.dev/doc/go1.27);
- [opções do Dependabot](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference).

## Em andamento

Nada.

## Decisões e porquês

**Decisões da pessoa responsável**

1. Fluxo com agentes de IA fora da revisão: "A parte de agente de IA pode deixar separado, vou
   usar meu modelo de trabalho já definido." (pedido 2).
2. Pilha, verificações e versões: decididas no pedido 3 e registradas nas
   [ADR 0014](../adr/0014-servidor-em-go-e-cliente-em-godot.md),
   [ADR 0015](../adr/0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md) e
   [ADR 0016](../adr/0016-versoes-fixadas-e-sem-subida-automatica-de-versao-maior.md). O que
   nelas é desenho do agente (pastas, a régua entre leve e pesado, a verificação `versoes`, o que
   conta como "linha") foi à pergunta "Quais ADRs você aceita?", com as três como opções. Resposta:
   "ADR 0014, ADR 0015, ADR 0016". As três foram aceitas com `tools/adr.py aceitar`.
3. Indícios do varredor de dados: pergunta "Posso liberar e enviar o ramo?", com as opções
   "Liberar e enviar" (recomendada) e "Quero conferir antes". Resposta: "Liberar e enviar
   (Recomendado)". Os indícios estão em "Problemas e lições".
4. Linha do PostgreSQL: pergunta "Qual linha do PostgreSQL fica fixada?", com as opções 18
   (recomendada) e 19. Resposta: "18 (Recomendado)".

**Escolhas do agente**

- Os documentos de design em `docs/design/` e a simulação em `docs/design/simulacao/` (escolha
  do agente): ficam juntos do que explicam, e o `docs/` já é a casa dos textos do repositório.
- As anotações da revisão foram para "O que foi feito", numa subseção (escolha do agente): o
  modelo do log não tem seção para notas, e a verificação `sessoes` cobra só os títulos de nível 2.
- O primeiro código do servidor é o teste de Sorte (escolha do agente): ele só existe no servidor
  (R-SOR-01), então não depende da dúvida A1 (como compartilhar o simulador), e demonstra a regra
  dos inteiros. O cliente ganhou só o projeto e o executor de testes, sem código de jogo, pelo
  mesmo motivo.
- Go 1.27.5 e Godot 4.7.2 (escolha do agente): as versões estáveis mais novas em 11/12/2026. A
  Go 1.27 saiu em agosto e a Godot 4.8 ainda estava em release candidate.
- O banco local aceita conexão sem senha e escuta só em 127.0.0.1 (escolha do agente): assim não
  há senha para guardar no repositório. A credencial de produção depende da decisão A2.
- O executor de testes do Godot é próprio, com a convenção "a função devolve texto vazio quando
  passa" (escolha do agente): não traz dependência de terceiros para o cliente.

## Verificação

**Verificado**

- `uv run ruff check .`: "All checks passed!". `uv run ruff format --check .`: 118 arquivos já
  formatados.
- `uv run pytest`: 2636 testes passaram, nenhum falhou (antes da sessão: 2593 passaram e 1
  falhava).
- `uv run python tools/verificar.py --base origin/main`: 18 verificações, 0 reprovações, 0 avisos,
  com a `versoes` nova passando.
- `uv run gdformat --check client`: 2 arquivos sem mudança. `uv run gdlint client`: "Success: no
  problems found".
- `gofmt -l server`: nenhum arquivo fora do formato.
- O pacote Go com `go vet`, `go build` e `go test -race -count=1` numa cópia do `server/` com a
  diretiva `go` trocada para 1.24, o Go instalado nesta máquina: os testes passaram.
- `docker compose -f compose.yaml config -q`: o arquivo é válido.
- A simulação de balanceamento, depois do ajuste de formatação: a saída é idêntica à de
  `resultados.txt` (`diff`, com 20.000 vidas por cenário e semente 42).
- Os hashes das ações (`actions/checkout` v7.0.1 e `actions/setup-go` v7.1.0) e as versões do
  Godot (4.7.2-stable), do Go (1.27.5) e da imagem do PostgreSQL (18.7-alpine): conferidos com
  `git ls-remote`, a lista de versões do Go e a lista de etiquetas do Docker Hub. O SHA-512 do
  Godot veio do `SHA512-SUMS.txt` da página de lançamento.
- O varredor de dados em cada commit (`--preparados`). Os indícios e a liberação estão em
  "Problemas e lições" e em "Decisões e porquês".

**Não verificado**

- Os dois fluxos (`verificar.yml` e `deploy.yml`) não rodaram no serviço de hospedagem: só foram
  conferidos por leitura, pelos testes de `tests/test_ci.py`. O resultado do `verificar.yml` no
  PR é a primeira conferência real. O `deploy.yml` só roda à mão ou em etiqueta.
- O Go 1.27 não rodou: esta máquina tem o Go 1.24, e baixar a versão nova é executar programa
  baixado, o que os guard rails não deixam. O código não usa nada depois da 1.24.
- O Godot não rodou: pela mesma regra, o motor não foi baixado aqui. O executor de testes, a
  importação do projeto e os dois testes do cliente só rodam no `deploy.yml`.
- Se o `ignore` de versão maior do Dependabot vale também para os PRs de segurança: a
  documentação lida não diz. A verificação `versoes` cobre esse caso para Go, Godot e
  PostgreSQL, mas não para os pacotes Python e as ações.
- A proteção do ramo principal no servidor: não há como conferir daqui.

## Problemas e lições

- **Teste velho no modelo.** `test_o_repositorio_e_baixado_sem_guardar_a_credencial` esperava
  um hash do `actions/checkout` que não é mais o do fluxo. O fluxo estava certo (v7.0.1). O teste
  novo não fixa o hash: confere que cada ação tem um hash só nos dois fluxos.
- **Commit antes de perguntar.** O commit `92ac366` (GDD, arquitetura e ADRs) foi feito com
  indícios do varredor, porque o `| tail` no comando escondeu o código de saída. Os indícios são
  do vocabulário do jogo: "raça" (as raças fictícias) e "genética" (a herança dos personagens), em
  `docs/design/GDD.md`, `docs/design/ARQUITETURA.md` e na simulação. O commit seguinte com
  indícios (`a855ba1`) trouxe só os que os documentos de processo do modelo já tinham (as
  definições de dado sensível e de sigilo). Nenhum achado em nenhum commit (`--so-achados`). Nada
  foi enviado antes da liberação da pessoa responsável. Lição: rodar o varredor sozinho e olhar o
  código de saída antes do commit.
- **O GDD vai acusar indícios em toda edição.** Raças e genética são parte do jogo. Vale decidir
  se o varredor ganha um jeito de liberar os documentos de design (ver "Pendências").
- **Programas que não se baixam aqui.** O Go 1.27 e o Godot não rodaram nesta máquina (ver "Não
  verificado"). A primeira execução real é a da integração contínua.

## Pendências

- [ ] (responsável) Ligar a proteção do ramo principal no servidor, como diz
  [`proteger-o-ramo-principal.md`](../processo/proteger-o-ramo-principal.md), exigindo o resultado
  `Portão`, e anotar a data no log da sessão seguinte.
- [ ] (responsável) Rodar o fluxo `Deploy` à mão no ramo desta sessão antes do merge, para a
  primeira execução real do pesado (Godot, `go test -race`, três sistemas).
- [ ] (responsável) Decidir as dúvidas de design D-01 (longevidade e morte) e D-02 (escala de dano
  e HP) e as metas da Seção 8.6 do GDD (perguntar). A simulação em `docs/design/simulacao/` serve
  para testar as opções.
- [ ] (responsável) Decidir as dúvidas de arquitetura A1 a A5 do guia (perguntar). Recomendações:
  A1 duas implementações com vetores-ouro, A2 Cloud Run com PostgreSQL, A3 geração durante o
  desenvolvimento, A4 Stable Audio Open Small com síntese procedural, A5 REST com JSON sem HMAC no
  cliente.
- [ ] (responsável) Decidir as demais decisões pendentes do GDD (D-04 a D-16), com prioridade para
  D-13 (público e classificação indicativa), D-14 (licença de assets e marca) e D-16
  (monetização), que afetam o lançamento (perguntar).
- [ ] (responsável) Decidir se os documentos de design ganham uma liberação permanente no varredor
  de dados, já que raça e genética fazem parte do jogo (perguntar). Opções: liberar a cada commit
  com `--so-achados` depois de conferir (como hoje) ou registrar a liberação de `docs/design/`
  numa ADR.

## Como desfazer

A sessão entra no ramo principal por um commit de merge. Para desfazê-la, numa sessão nova:

```bash
git revert -m 1 <commit de merge desta sessão>
```

Isso cria um commit de reversão. Nada do histórico é apagado.

Nenhuma operação externa. O PR #2 foi aberto em rascunho; fechá-lo sem merge desfaz a sessão.
