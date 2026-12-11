# Guia de Arquitetura Básica — Projeto RPG Mobile

> **Versão:** 0.4 (fusão de diários) — 11/12/2026
> **Referência de design:** [GDD](GDD.md) v0.4 (os IDs `R-XXX-nn` citados aqui estão definidos lá).
> **Decisões já registradas:** [ADR 0014](../adr/0014-servidor-em-go-e-cliente-em-godot.md) (pilha e pastas), [ADR 0015](../adr/0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md) (verificações no PR e no deploy) e [ADR 0016](../adr/0016-versoes-fixadas-e-sem-subida-automatica-de-versao-maior.md) (versões fixadas). As dúvidas A1–A5 da Seção 8 foram decididas na sessão 2026-12-11-03: [ADR 0017](../adr/0017-simulador-duplo-em-gdscript-e-go-com-vetores-ouro.md) (simulador), [ADR 0018](../adr/0018-hospedagem-portavel-entre-aws-e-magalu-cloud.md) (hospedagem), [ADR 0019](../adr/0019-arte-e-som-gerados-no-desenvolvimento-com-curadoria.md) (quando gerar arte e som), [ADR 0020](../adr/0020-audio-gerado-no-gcp.md) (áudio) e [ADR 0021](../adr/0021-comunicacao-por-grpc-com-protobuf.md) (protocolo); a licença dos assets está na [ADR 0022](../adr/0022-assets-nome-e-marca-sob-cc-by-nc-4-0.md).

## Histórico de versões

| Versão | Mudanças |
|---|---|
| 0.1 | Versão original. |
| 0.2 | 1. Fatos sobre tecnologias conferidos e corrigidos (Nano Banana 3, Lyria, licença do AudioGen, versão do Godot, API alvo do Android). 2. Antifraude ampliado: semente de encontros, relógio do servidor, janela única, `sim_version`, idempotência. 3. HMAC no cliente removido. 4. Armadilhas de determinismo entre Godot e Go. 5. Esboço do modelo de dados. 6. Segredos e licenças. 7. Checklist de lançamento. 8. Dúvidas A1–A5 com **recomendação** (a decisão continua com o autor). |
| 0.3 | A1–A5 decididas pelo autor (ADRs 0017 a 0021): hospedagem portável entre AWS e Magalu Cloud no lugar do GCP; gRPC com protobuf no lugar de REST e JSON; todo o áudio gerado no GCP. Janela offline por aparelho, com fusão de diários (GDD R-SYNC-03). |
| 0.4 | Fusão de diários (GDD D-17): até 2 janelas ativas por conta, lotes em ordem de chegada, custódia de itens por janela e teto de XP da conta inteira. |

---

## 1. Visão geral da stack e fluxo macro

| Pilar | Tecnologia | Versão / observação |
|---|---|---|
| Cliente mobile | **Godot Engine** (GDScript) | Linha 4.7, fixada em 4.7.2 (ADR 0016). A 4.8 estava em release candidate em dez/2026. |
| Servidor autoritativo | **Go** | Linha 1.27, fixada em `server/go.mod` (ADR 0016). Banco PostgreSQL na linha 18, em `compose.yaml` para o desenvolvimento local; em produção, PostgreSQL gerenciado ([ADR 0018](../adr/0018-hospedagem-portavel-entre-aws-e-magalu-cloud.md)) |
| Arte 2D | **Nano Banana** (família Gemini Image) | Nano Banana 3 lançado em 08/12/2026: fundo transparente, camadas, SynthID + C2PA. Recursos novos na API v1beta; preço ainda não publicado |
| Música | **Lyria** | Lyria 3.5 (preview, Gemini API/AI Studio); no Vertex AI: Lyria 3 e Lyria 3 Pro (preview). Saída em MP3 |
| Voz | Cloud Text-to-Speech (Chirp 3 HD / Gemini-TTS) | Interjeições, NPCs, narração de tutorial |
| SFX | **Stable Audio Open Small** numa máquina do GCP, síntese procedural e bancos CC0 | [ADR 0020](../adr/0020-audio-gerado-no-gcp.md); **AudioGen descartado** (pesos não comerciais) |
| Infra do servidor | **AWS ou Magalu Cloud**, portável: contêiner + PostgreSQL gerenciado, sem serviço exclusivo | [ADR 0018](../adr/0018-hospedagem-portavel-entre-aws-e-magalu-cloud.md). O GCP fica só no pipeline de áudio ([ADR 0020](../adr/0020-audio-gerado-no-gcp.md)) |
| Protocolo | **gRPC com protobuf** | [ADR 0021](../adr/0021-comunicacao-por-grpc-com-protobuf.md); contrato em `server/api/proto/` |

```
+-----------------------------------------------------------------------+
|                 PIPELINE DE CRIAÇÃO (DESENVOLVIMENTO)                  |
|  [Nano Banana] --> PNG RGBA / tilesets  --> curadoria humana --> /assets|
|  [GCP: Lyria / TTS / SFX] --> MP3/WAV --> edição de loop --> OGG --> /assets |
+-----------------------------------+-----------------------------------+
                                    | empacotado no app (ou CDN/DLC)
                                    v
+-----------------------------------------------------------------------+
|                    CLIENTE MOBILE (GODOT)                              |
| - Mapa 2D, UI touch           - Simulador determinístico (inteiros)    |
| - Diário offline append-only  - Encontros derivados da SEMENTE da janela|
|   com encadeamento por hash   - Drops 100% locais                      |
| - Token de janela offline ASSINADO PELO SERVIDOR (não forjável)        |
| * Sem Sorte, sem tabelas reais, sem chaves secretas                    |
+-----------------------------------+-----------------------------------+
                                    | gRPC (HTTP/2) + protobuf, pacote jogo.v1
                                    | Envia: lote {id idempotente, token da janela,
                                    |   sim_version, encontros, comandos, resultados}
                                    v
+-----------------------------------------------------------------------+
|                  SERVIDOR AUTORITATIVO (GO)                            |
| - Verifica token, relógio do servidor, orçamento de tempo              |
| - Regera encontros pela semente; re-simula com a mesma sim_version     |
| - RNG do servidor (crypto/rand) para Level Up, genética, drops, morte  |
| - Transações ACID: casamento entre contas, mercado com custódia        |
| - Carrega /config/mock (público) ou /config/official (injetado no deploy)|
+-----------------------------------------------------------------------+
```

---

## 2. Cliente mobile (Godot)

### 2.1 Cenas e módulos

* **`WorldMap`** (`TileMapLayer` + `CharacterBody2D`): exploração *top-down*. Os encontros **não** usam `randi()` local: derivam da semente da janela (R-SYNC-04).
* **`BattleScene`:** separa a **lógica pura** (módulo do simulador, sem dependência de nós ou cenas) da **apresentação** (animações). A lógica recebe estado e comandos e devolve eventos. A cena só reproduz esses eventos.
* **`OfflineJournal`:**
  * **Somente acréscimo:** cada registro inclui `hash(registro_anterior)` (detecta remoções no meio).
  * **Gravação atômica:** grava num arquivo temporário e depois renomeia, para sobreviver se o Android encerrar o processo.
  * **Bloqueio suave:** usa a validade do token do servidor mais um relógio monotônico local (`Time.get_ticks_msec()` não volta quando o relógio do sistema é adiantado). Também verifica de forma conservadora a data do sistema.
  * Agenda uma **notificação local** perto do fim das 72h.
* **Criptografia local** (`FileAccess.open_encrypted_with_pass`): apenas **desestimula curiosos**. A chave está no app, e o app é MIT. A integridade real vem do servidor.

### 2.2 Precisão matemática — regras para GDScript

| Regra | Motivo |
|---|---|
| Use apenas `int` no simulador; `clampi`, `mini`, `maxi`, `absi` | `clamp`, `floor`, `min` e `max` aceitam ou devolvem `float` |
| Nunca misture literal `float` (`1.0`, `0.5`) em expressões do simulador | Um operando `float` contamina a expressão inteira |
| Multiplique antes de dividir | `10 * (1 / 2) == 0` em divisão inteira |
| Não dependa da ordem de `Dictionary`; itere listas ordenadas | Para paridade com o Go (ver 3.3) |
| Implemente o ATB por eventos (R-ATB-06) | Evita 1000 iterações vazias por turno no nível 1 |

---

## 3. Servidor autoritativo (Go)

### 3.1 Estrutura de pacotes

```text
/server
  ├── cmd/api/              # servidor HTTP
  ├── internal/
  │   ├── battle/           # simulador puro (inteiros) — versionado: battle/v1, battle/v2…
  │   ├── encounter/        # geração determinística de encontros a partir da semente
  │   ├── sync/             # validação de lotes, idempotência, orçamento de tempo, Baú
  │   ├── progression/      # Level Up, Maestria, Sorte, velhice/morte
  │   ├── genetics/         # casamento, herança (soma 14)
  │   ├── market/           # anúncios com custódia, compra/venda, rankings
  │   ├── social/           # denúncia, bloqueio, filtro de nomes
  │   ├── account/          # autenticação, exclusão de conta + anonimização da genealogia
  │   └── configloader/     # carrega e VALIDA (schema) mock/official
  ├── migrations/           # SQL versionado
  └── api/proto/            # contrato gRPC com o cliente (ADR 0021)
```

### 3.2 Fluxo de sincronização (revisado)

1. **Autenticação e idempotência.** Cada lote tem `batch_id`. Reenviar um lote já processado devolve a mesma resposta, sem duplicar nada.
2. **Validação do token da janela.** O servidor confere a assinatura e verifica que é a **janela ativa do aparelho** (R-SYNC-03). Os lotes da conta entram numa fila e são aplicados **um por vez, na ordem de chegada** (R-SYNC-08), com um bloqueio por conta no banco (`SELECT … FOR UPDATE` na linha da conta).
   * **Fusão (R-SYNC-09):** cada lote é re-simulado contra o retrato do personagem gravado na abertura da sua janela; XP, drops e treino de ofício **somam** ao estado oficial, e o nível é recalculado pelo XP total.
   * **Custódia (R-SYNC-10):** o lote só pode gastar itens da custódia da sua janela; gastar fora dela é fraude e rejeita o lote (R-SYNC-07). Na resposta, o que sobrou na custódia volta à conta, e a nova janela leva de novo os itens livres.
3. **Tempo.** Usa o relógio do servidor: `agora − início_da_janela ≤ 72h + tolerância`. Confere o orçamento de tempo das lutas e o teto de XP por hora real (R-SYNC-05).
4. **Encontros.** Regera a sequência a partir de `(semente, mapa, passo)` e compara com a sequência reportada (R-SYNC-04).
5. **Re-simulação** com o pacote `battle/<sim_version>` informado (R-SYNC-06). Qualquer divergência rejeita o **lote inteiro** (R-SYNC-07).
6. **Individualização e Baú:** sorteio de `P_ind` com as tabelas do `/config`, teste `(1000 − P_ind) ≤ Sorte` (R-MON-03, R-MON-04).
7. **Level Ups em sequência,** na ordem de R-LVL-02, com morte retroativa (R-LVL-03).
8. **Resposta consolidada,** numa única transação de banco: novo estado oficial, Baú e **novo token de janela** com nova semente.

### 3.3 Armadilhas de determinismo entre Go e GDScript

* **A ordem de iteração de `map` no Go é aleatória de propósito.** Proíba `map` no pacote `battle` (pode virar regra de lint ou teste).
* **Os `Dictionary` do Godot preservam a ordem de inserção.** Por isso o mesmo algoritmo pode "funcionar" no cliente e falhar no servidor. É um excelente exemplo para aula.
* **Divisão e resto:** ambos truncam em direção a zero. Mesmo assim, inclua operandos negativos nos vetores de teste.
* **Overflow:** o `int` do GDScript tem 64 bits. No Go, use `int64` explicitamente no simulador.

### 3.4 Modelo de dados (esboço)

```text
accounts(id, created_at, status, deleted_at)
devices(id, account_id, last_seen)
offline_windows(id, account_id, device_id, seed, starts_at, expires_at, active)   -- 1 ativa por aparelho, até 2 por conta
window_snapshots(window_id, character_id, level, xp, attrs..., equipment...)      -- retrato na abertura (R-SYNC-09)
window_custody(window_id, item_id, quantity)                                       -- itens levados pela janela (R-SYNC-10)
sync_batches(id, account_id, window_id, received_at, status, response_hash)       -- idempotência
characters(id, account_id, race_lineage, sex, profession, level, attrs..., caps..., old_age_level, alive)
character_secrets(character_id, luck_permille, mastery_permille)                   -- nunca exposta pela API
lineage(child_id, mother_id NULL, father_id NULL)                                  -- NULL = Ancestral Desconhecido
marriages(id, char_a, char_b, started_at, ended_at, end_reason)
items(id, owner_account_id, template_id, ...)
market_listings(id, item_id, seller_account_id, price, status)                     -- item em CUSTÓDIA do servidor
reports(id, reporter, target, kind, status) / blocks(account_id, blocked_account_id)
```

* **Custódia no mercado:** anunciar retira o item do inventário local **no momento do anúncio** (exige estar online). Assim, um item à venda nunca pode ser usado offline.

---

## 4. Pipeline visual (Nano Banana)

* **Fatos conferidos (dez/2026):**
  * O **Nano Banana 3** (08/12/2026) gera **fundo transparente** e **decompõe imagens em camadas**.
  * Toda imagem carrega **SynthID** e **Content Credentials (C2PA)**.
  * Os recursos novos estão na API **v1beta**, e o preço da API ainda não foi publicado.
  * **Confirme os nomes exatos dos parâmetros na documentação oficial** antes de escrever os scripts. O v0.1 citava `background: "transparent"` sem fonte.
* **Recomendações:**
  * **Versione os prompts** e a "folha de estilo" junto com os assets (`/assets-src/prompts/…`). Registre o **ID e a versão do modelo** usados em cada asset.
  * Faça **curadoria humana** e edição de cada sprite aprovado (consistência de pixel, alinhamento das *spritesheets*). Isso também fortalece a autoria humana dos assets.
  * Os 40 arquétipos (4 raças × 2 sexos × 5 profissões) seguem o fluxo do v0.1: sprite racial base, depois edição *image-to-image* por profissão.

---

## 5. Pipeline de áudio no GCP ([ADR 0020](../adr/0020-audio-gerado-no-gcp.md))

* **Música:**
  * **Lyria 3.5** está em preview na Gemini API e no AI Studio.
  * No **Vertex AI**, a documentação lista o **Lyria 3** (clipes de até 30 s) e o **Lyria 3 Pro** (faixas com estrutura). Confirme a disponibilidade antes de fixar o pipeline.
  * **Saída em MP3:** o MP3 tem silêncio de *padding* que quebra loops. Gere trechos mais longos, recorte o loop num editor e exporte em **OGG Vorbis** com os pontos de loop configurados no Godot.
* **Voz:** Chirp 3 HD / Gemini-TTS (Cloud TTS).
* **SFX:** Stable Audio Open Small numa máquina do GCP, mais síntese procedural e bancos CC0 (A4).

---

## 6. Segredos, configuração e licenças

* **`/config/official`** fica num **repositório privado separado** ou num gerenciador de segredos (1Password ou o do provedor de hospedagem, AWS ou Magalu Cloud) e é injetado só no deploy. **`.gitignore` sozinho não basta.**
* **Varredura de segredos** no pre-commit e na CI (por exemplo, gitleaks).
* **O mesmo schema** (JSON Schema) para mock e official, validado ao iniciar o servidor. O servidor recusa subir com configuração inválida.
* **Licenças:**
  * código MIT;
  * `/assets`, nome e logotipo sob CC BY-NC 4.0 ([ADR 0022](../adr/0022-assets-nome-e-marca-sob-cc-by-nc-4-0.md));
  * arquivo `LICENSES.md` listando os modelos de IA usados e os termos de cada um.

---

## 7. Checklist de lançamento (mobile)

| Item | Referência |
|---|---|
| Android: target **API 36** (obrigatório para apps novos desde 31/08/2026) | Google Play |
| iOS: build em macOS com Xcode; conta no Apple Developer Program | Apple |
| **Exclusão de conta dentro do app** + anonimização da genealogia | Apple 5.1.1(v), LGPD, GDD R-SOC-03 |
| Filtro de nomes, **denúncia**, **bloqueio**, contato publicado | Apple 1.2, GDD R-SOC-01 |
| Nada aleatório à venda | ECA Digital, GDD R-SOC-04 |
| Classificação indicativa (ClassInd/IARC) | GDD `D-13` |
| Política de privacidade; "Data safety" (Play) e "Privacy Nutrition Label" (Apple) | LGPD, lojas |
| Conta de demonstração para a revisão da Apple | Apple 2.1 |
| Recuperação de conta; *login* (se usar login social, avaliar a exigência de opção equivalente da Apple, guideline 4.8) | Apple |

---

## 8. Decisões arquiteturais — recomendações

> As cinco dúvidas foram decididas pelo autor na sessão 2026-12-11-03. Cada uma tem uma ADR; abaixo ficam a decisão, o que mudou em relação à recomendação da v0.2 e o porquê.

### A1 — Compartilhamento do simulador

**Decidido: Opção A (GDScript + Go) com vetores-ouro e testes diferenciais** ([ADR 0017](../adr/0017-simulador-duplo-em-gdscript-e-go-com-vetores-ouro.md)).

* Os **vetores-ouro** ficam em `/shared-sim/golden/*.json`. Cada vetor cita a regra que exercita, por exemplo:
  ```json
  {"rule": "R-HIT-01", "sim_version": 1, "combatants": [...], "commands": [...], "expected_events": [...]}
  ```
* Os **testes diferenciais** geram milhares de lutas aleatórias (semente fixa) e comparam as saídas das duas implementações na CI.
* **Opção C (nova):** rodar o simulador GDScript num **Godot headless no servidor** apenas para auditoria. Dá fonte única de verdade, sem compilação cruzada, mas é mais lenta e acrescenta um processo extra no deploy. Fica como plano B se a paridade virar um problema.
* A **Opção B** (Go embutido via GDExtension) continua desaconselhada para o curso, pela compilação cruzada no iOS e no Android.

### A2 — Banco e hospedagem

**Decidido: hospedagem portável entre AWS e Magalu Cloud, com PostgreSQL** ([ADR 0018](../adr/0018-hospedagem-portavel-entre-aws-e-magalu-cloud.md)). A v0.2 recomendava Cloud Run (GCP); o padrão de hospedagem do autor é AWS ou Magalu Cloud.

* O servidor Go roda em **contêiner**; o banco é **PostgreSQL gerenciado**. Nada de serviço exclusivo de um provedor: o que muda entre eles entra por configuração.
* Casamento e mercado são transações entre **duas contas**: Postgres com `SELECT … FOR UPDATE` resolve isso de forma direta.
* **Ambiente local:** `podman compose up` (Postgres + servidor).
* **A conferir:** os serviços de contêiner e de PostgreSQL gerenciado da Magalu Cloud e o armazenamento compatível com S3, numa sessão com fontes.

### A3 — Quando gerar imagens e sons

**Decidido: Opção A (durante o desenvolvimento, com curadoria)** ([ADR 0019](../adr/0019-arte-e-som-gerados-no-desenvolvimento-com-curadoria.md)).

* A Opção B (retrato único por nascimento) fica como **recurso pós-lançamento opcional**, a avaliar quando o preço do Nano Banana 3 for publicado e com cota por conta.

### A4 — SFX

**Decidido: todo o áudio gerado no GCP** ([ADR 0020](../adr/0020-audio-gerado-no-gcp.md)). Para os SFX:

* **Stable Audio Open Small** (Stability AI Community License: uso comercial permitido abaixo de US$ 1 milhão de receita anual), rodando sob demanda numa máquina do GCP;
* mais **síntese procedural** para interface e efeitos retrô (muito didático);
* mais bancos **CC0** para preencher lacunas.
* **AudioGen está vetado:** os pesos são CC-BY-NC 4.0, sem uso comercial.
* Veo (Opção B do v0.1) só para ambientes longos, por custo.

### A5 — Protocolo e armazenamento

**Decidido: gRPC com protobuf, sem HMAC no cliente** ([ADR 0021](../adr/0021-comunicacao-por-grpc-com-protobuf.md)). A v0.2 recomendava REST com JSON.

* Contrato em arquivos **protobuf** (`/server/api/proto/`), com os serviços e as mensagens; o diário offline usa as mesmas mensagens.
* Versão no nome do pacote (`jogo.v1`), mais `client_version` e `sim_version` em cada lote.
* **A conferir antes de implementar o cliente de rede:** o Godot não traz cliente gRPC de fábrica. É preciso escolher um plugin ou uma ponte, conferir a licença (ADR 0007) e o HTTP/2 em Android e iOS; sem caminho viável, a decisão volta ao autor.
* Só têm valor de segurança os **tokens assinados pelo servidor** (por exemplo, Ed25519). O cliente guarda e reenvia, mas não consegue forjá-los.

---

## 9. Estrutura do repositório

O que já existe (sessão 2026-12-11-01):

```text
/
├── server/                 # Go (MIT): go.mod e o primeiro pacote (teste de Sorte, R-SOR-02)
├── client/                 # Godot (MIT): project.godot e o executor de testes sem tela
├── docs/design/            # este guia, o GDD e a simulação de balanceamento
├── compose.yaml            # PostgreSQL para o desenvolvimento local (podman compose / docker compose)
├── .github/workflows/      # verificar.yml (PR, leve) e deploy.yml (pesado) — ADR 0015
├── docs/adr/, docs/sessoes/, tools/, .agents/   # o processo de trabalho, vindo do modelo
└── LICENSE                 # MIT (código)
```

O que vem a seguir, conforme as ADRs 0017 a 0022:

```text
├── shared-sim/             # SPEC.md (pseudocódigo canônico) e golden/ (vetores-ouro por regra R-*) — ADR 0017
├── config/schema/          # JSON Schema comum a mock e official
├── config/mock/            # valores didáticos (MIT); /config/official fica fora do repositório
├── assets/                 # CC BY-NC 4.0 (ADR 0022)
├── assets-src/prompts/     # prompts e folha de estilo versionados
└── LICENSES.md             # assets, modelos de IA e terceiros
```

## 10. Verificações: o que roda no PR e o que roda no deploy

A régua e os motivos estão na [ADR 0015](../adr/0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md).

| Fluxo | Quando roda | O que confere |
|---|---|---|
| `verificar.yml` (leve) | Todo PR, todo envio ao ramo principal e à mão | ruff; `gofmt`, `go vet` e `go build`; `gdformat --check` e `gdlint`; todas as verificações de `tools/verificar.py` (sessões, ADRs, índices, commits, dados protegidos, versões); verificações de processo e ganchos sem o uv |
| `deploy.yml` (pesado) | À mão e em cada etiqueta `v*` | Testes das ferramentas em Linux, macOS e Windows; os mesmos testes sem o uv; `go test -race`; Godot 4.7.2 baixado e conferido pelo SHA-512, importação do projeto e testes sem tela. A etapa de publicação entra com o primeiro provedor escolhido ([ADR 0018](../adr/0018-hospedagem-portavel-entre-aws-e-magalu-cloud.md)) |

---

## Fontes (dez/2026)

* Nano Banana 3: https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/
* Recursos na API v1beta: https://flaviocopes.com/nano-banana-3/
* Lyria 3.5: https://ai.google.dev/gemini-api/docs/models/lyria-3.5
* Lyria 3 no Vertex AI: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/lyria/lyria-3
* Godot 4.7: https://godotengine.org/releases/4.7/
* Licença AudioCraft/AudioGen: https://huggingface.co/spaces/facebook/MusicGen/raw/5325fcc37771a4fe5fc34a557e23b4988718602d/README.md
* Stable Audio Open Small: https://stability.ai/news/stability-ai-and-arm-release-stable-audio-open-small-enabling-real-world-deployment-for-on-device-audio-control
* Google Play target API: https://support.google.com/googleplay/android-developer/answer/11926878?hl=en
* Apple App Review Guidelines: https://developer.apple.com/app-store/review/guidelines/
* Apple 5.1.1(v): https://developer.apple.com/help/app-review/guideline-reference/5-1-1-account-deletion
