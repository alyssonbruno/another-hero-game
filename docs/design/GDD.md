# Game Design Document (GDD) — Projeto RPG Mobile (Título Provisório)

> **Versão:** 0.4 (regras da fusão de diários) — 11/12/2026
> **Plataformas-alvo:** Android (Google Play) e iOS (App Store)
> **Duplo propósito:** produto comercial **e** estudo de caso em cursos de Game Design e desenvolvimento de jogos.

## Histórico de versões

| Versão | Mudanças |
|---|---|
| 0.1 | Versão original do autor. |
| 0.2 | 1. **IDs de regra** (`R-XXX-nn`) para rastrear regra → teste → código. 2. **Forma canônica em inteiros** de todas as fórmulas (Seção 8). 3. Ambiguidades resolvidas como **proposta** ou abertas como **decisão pendente** (`D-nn`). 4. Problemas encontrados na simulação marcados com **⚠ REPROVADO NA SIMULAÇÃO** (detalhes nas anotações da revisão, no [log da sessão 2026-12-11-01](../sessoes/2026-12-11-01-fundacao-do-jogo.md)). 5. Novas seções: 8.6 (metas de balanceamento), 9 (segurança social e lojas), 10 (sistemas a especificar), 11 (decisões pendentes). **Nenhuma regra de design do autor foi removida.** As regras reprovadas continuam no texto, marcadas, até a decisão do autor. |
| 0.3 | Decisões do autor sobre as pendências da v0.2, com a análise em [`PENDENCIAS.md`](PENDENCIAS.md) e as respostas no [log da sessão 2026-12-11-03](../sessoes/2026-12-11-03-pendencias-do-gdd.md): metas da 8.6 com valores; velhice normalizada e risco crescente (D-01); atributo como bônus sobre uma base por nível (D-02); Sorte em `1/2^d` (META-04); D-04 a D-16 decididas (a D-13 provisoriamente). Regras substituídas: R-FAM-04, R-FAM-09, R-SYNC-03, R-SOR-01, R-SOR-04 e as fórmulas 8.1 a 8.3. Nova pendência: D-17 (regras da fusão de diários). |
| 0.4 | D-17 decidida pelo autor (análise em [`PENDENCIAS.md`](PENDENCIAS.md), Seção 18; respostas no [log da sessão 2026-12-11-04](../sessoes/2026-12-11-04-fusao-de-diarios.md)): R-SYNC-03 reescrita com o limite de 2 janelas; R-SYNC-05 com o teto da conta inteira; novas R-SYNC-08 (ordem de chegada), R-SYNC-09 (personagem em dois aparelhos) e R-SYNC-10 (custódia por janela). Observação de lore: raças iguais na longevidade. |

### Convenções deste documento

* **`R-XXX-nn`** — regra normativa. Testes automatizados devem citar o ID da regra que verificam.
* **`D-nn`** — decisão de design (lista na Seção 11, com a situação de cada uma).
* **⚠** — regra com problema conhecido.
* **Notação:** o texto usa decimais (`0.10`, `25%`) para facilitar a leitura. **A implementação usa somente inteiros**, conforme a Seção 8.0.

> **Nota de projeto e uso didático:** este jogo foi concebido para servir como estudo de caso e exemplo prático em cursos de **Game Design**. Por isso, a arquitetura de sistemas, a modelagem matemática e a documentação priorizam a **clareza didática**.
>
> * **Licença do código:** MIT. **Assets** (arte, áudio), **nome e marca**: CC BY-NC 4.0 ([ADR 0022](../adr/0022-assets-nome-e-marca-sob-cc-by-nc-4-0.md)). Textos: CC BY 4.0.
> * **Dados de balanceamento:** as tabelas oficiais (drops, variação individual de monstros, curvas de probabilidade, constantes econômicas) **não** ficam no repositório público. O repositório contém apenas os **valores e fórmulas didáticas de referência (mock)** da Seção 8.
> * **Esclarecimento importante (v0.2):** manter as tabelas privadas preserva a *surpresa* do balanceamento, mas **não é uma medida de segurança**. Com muitos jogadores, as taxas reais podem ser estimadas estatisticamente. A segurança do jogo vem **exclusivamente da autoridade do servidor** (Seção 2).

---

## 1. Visão geral do jogo

* **Gênero:** RPG em turnos (*turn-based RPG*).
* **Plataforma:** mobile (Android e iOS).
* **Estilo visual:** 2D, Fantasia Medieval *Light* (cores vibrantes e amigáveis, boa leitura em telas pequenas, tom acessível).
* **Movimentação e ações:** inspirado em *Pokémon* clássico (exploração livre em mapa 2D, com transição para uma cena tática de batalha em turnos).
* **Modo de jogo:** híbrido, *offline-first* com comunidade online. O jogador progride sozinho mesmo sem internet. Ele se conecta ao servidor para:
  * validar o histórico;
  * resolver subidas de nível;
  * abrir o Baú de Sincronização;
  * casar personagens com outros jogadores;
  * consultar rankings;
  * negociar no mercado.
* **Público e classificação indicativa:** **18+ no lançamento, em caráter provisório** (`D-13`). A decisão final espera a leitura da Lei 15.211/2025 e do guia da classificação indicativa com fontes conferidas, porque afeta as obrigações do ECA Digital (Seção 9).
* **Roadmap pós-lançamento:** Guildas, PvP e Luta por Território.

---

## 2. Arquitetura offline × online, determinismo e individualização

### 2.1 Sincronização e limite offline

* **R-SYNC-01 — Janela offline de 72h (bloqueio suave).** O cliente permite jogar offline por até 72 horas **medidas pelo relógio do servidor** a partir da última sincronização válida (v0.2: o relógio do aparelho não é confiável). Ao atingir o limite, ativa-se o **bloqueio suave**: ganho de XP e drops e início de novas batalhas ficam pausados até a sincronização. Menus, inventário e fichas continuam acessíveis.
  * Para impor o bloqueio sem internet, o cliente usa um **token de janela offline assinado pelo servidor** (contendo início, validade e semente de encontros) e um relógio monotônico local. Detalhes no Guia de Arquitetura.
* **R-SYNC-02 — Autoridade final do servidor.** Todo progresso offline é uma **proposta auditável**. O resultado definitivo só existe depois da validação online.
* **R-SYNC-03 — Fusão de diários.** *(decisão v0.3, `D-10`; regras na v0.4, `D-17`)* Uma conta pode ter **uma janela offline por aparelho**, no máximo **2 janelas ativas** ao mesmo tempo, e o servidor **funde** os diários na sincronização: nada do que foi jogado num aparelho se perde por ter jogado em outro. As regras da fusão são a R-SYNC-08 a R-SYNC-10. Com elas, um lote só é recusado por fraude (R-SYNC-07), nunca por conflito entre aparelhos.
* **R-SYNC-04 — Encontros verificáveis.** *(proposta v0.2)* Os encontros offline **não são escolhidos livremente pelo cliente**. Eles derivam de forma determinística de `(semente_da_janela, mapa, contador_de_passos)`, e o servidor regera a sequência para conferir.
* **R-SYNC-05 — Orçamento de tempo.** *(proposta v0.2; teto da conta na v0.4)* A soma das durações mínimas plausíveis das lutas de um lote não pode exceder o tempo real decorrido (pelo relógio do servidor). Há um teto de XP por hora real (valor no `/config`; Seção 8.8), que vale para a **conta inteira**, somando todos os aparelhos: uma fazenda de aparelhos não multiplica o ganho.
* **R-SYNC-06 — Versão do simulador.** *(proposta v0.2)* Cada batalha registra a `sim_version` usada. O servidor re-simula com a **mesma versão** e mantém ao menos a versão anterior durante uma janela de transição.
* **R-SYNC-07 — Lote atômico.** *(proposta v0.2)* Um lote de sincronização é aceito ou rejeitado **por inteiro**. Fraude comprovada rejeita o lote e registra o caso para análise.
* **R-SYNC-08 — Ordem de chegada.** *(nova na v0.4, `D-17`)* O servidor aplica os lotes da conta **na ordem em que chegam**, um por vez. O relógio do aparelho não conta (R-SYNC-01).
* **R-SYNC-09 — Personagem em dois aparelhos.** *(nova na v0.4, `D-17`)* Um personagem pode jogar nos dois aparelhos. Cada lote é conferido contra o **retrato do personagem na abertura da sua janela**, e cada luta vale com os atributos da época (como na R-LVL-03). O que soma se funde sem regra: XP, drops e treino de ofício se somam, e o servidor **recalcula o nível pelo XP total**, resolvendo cada Level Up uma vez só (R-LVL-02). Se o personagem morrer num lote, as lutas dele nos lotes seguintes continuam válidas e os drops ficam, mas o XP dele se perde (como na `D-11`).
  * **Exemplo** (1.000 XP por nível): Nível 20 com 900 XP; o aparelho A ganha 120 e o B ganha 80. Em qualquer ordem, o resultado é Nível 21 com 100 XP, porque `900 + 120 + 80 = 1.100`. A soma comuta; só o que não é soma (a morte, o equipamento final) depende da ordem.
* **R-SYNC-10 — Custódia por janela.** *(nova na v0.4, `D-17`)* Ao abrir, a janela leva para o aparelho, **em custódia**, os itens livres da conta; a janela seguinte leva o que sobrou. Um aparelho só gasta o que está na sua custódia, então nenhum item se gasta duas vezes. Os drops ganhos offline ficam na custódia da janela até a sincronização, que devolve à conta o que sobrou. Equipamento vestido não se gasta e serve aos dois aparelhos; se mudar offline, vale o do último lote aceito. Item anunciado no mercado já está em custódia do servidor e não entra em janela.

### 2.2 Fronteira entre determinismo (combate) e RNG (servidor)

* **R-DET-01 — Combate 100% determinístico** (PvE e futuro PvP). Mesmos combatentes, atributos, `sim_version` e comandos levam a um resultado idêntico, **bit a bit**, no cliente e no servidor.
* **R-DET-02 — Matemática inteira.** Nenhum valor de ponto flutuante participa da simulação de combate nem dos testes de Sorte (Seção 8.0).
* **R-DET-03 — RNG só no servidor online.** Só usam sorteio:
  * os atributos de nascimento;
  * os ganhos de Level Up e a evolução da Sorte;
  * a herança genética;
  * o teste de morte por velhice;
  * a individualização de drops;
  * os variantes de elite em encontros iniciados online.

### 2.3 Monstros offline × individualização online (Baú de Sincronização)

* **R-MON-01 — Arquétipo fixo offline.** Offline, o jogador enfrenta o arquétipo padrão da espécie, com **atributos de combate fixos por espécie e nível**. Uma vitória legítima offline nunca vira derrota na auditoria.
* **R-MON-02 — Drops garantidos imediatos.** Ao vencer offline, o jogador recebe no inventário local (na custódia da janela, R-SYNC-10) apenas os drops com `P_ocorrer = 1000‰`.
* **R-MON-03 — Individualização na sincronização.** Para cada monstro derrotado e validado, o servidor sorteia a chance individual `P_ind` de cada item não garantido, a partir da distribuição `F_item` da tabela de drop: um intervalo uniforme por item (Seção 8.7, `D-06`).
* **R-MON-04 — Teste de Sorte do drop.** O item é concedido se `(1000 − P_ind) ≤ Sorte` (em milésimos; Seção 8.0). Os itens aprovados vão para o **Baú de Sincronização**.
* **Nota de design (v0.2):** a chance efetiva de drop é `Pr[P_ind ≥ 1000 − Sorte]`. Portanto, quem realmente controla a raridade é a **distribuição `F_item`**. Com Sorte máxima de 900‰, um item cujo `P_ind` nunca passa de 100‰ **jamais cai para ninguém**. Na v0.3, a configuração recusa esse item (R-MON-06, Seção 8.7).
* **R-MON-05 — Elites só online.** Variações nos atributos de combate dos monstros (variantes de elite) ocorrem apenas em encontros iniciados no modo online.

### 2.4 Level Up offline (resolução tardia)

* **R-LVL-01 — Level Up pendente.** Ao atingir o XP de um novo nível offline, o personagem recebe a marca **Level Up Pendente** e continua acumulando XP. **Os atributos não mudam offline.** As lutas seguintes usam os atributos atuais.
* **R-LVL-02 — Resolução sequencial.** Na sincronização, o servidor processa cada nível pendente **nesta ordem**:
  1. ganhos de atributos (ponderados pela Maestria);
  2. teste de evolução da Sorte;
  3. no Nível 10, fixação do marco da velhice;
  4. se o personagem estiver na velhice, teste de morte.
* **R-LVL-03 — Morte retroativa.** Se o personagem morrer num nível pendente, as lutas do lote **continuam válidas** (foram travadas com os atributos da época). Os níveis seguintes são descartados. O XP excedente **se perde**, e a tela de resolução de Level Ups explica o que aconteceu (`D-11`, decidida).

---

## 3. Personagens, conta e sistema de família

### 3.1 Conta, nascimento e profissão

* **R-ACC-01 — Limite da conta:** até **9 personagens** simultâneos (até 3 parties de 3).
* **R-ACC-02 — Personagens originários:** *(decisão v0.3, `D-12`)* a conta cria personagens de raça originária **livremente, enquanto houver vaga** (R-ACC-01). Originários começam com Sorte 100‰ (R-SOR-03).
  * **Consequência aceita:** casamento e herança valem pelo que trazem (genética mista, Sorte herdada de 200‰ a 300‰ em média, segundo o lab), não pela falta de alternativa.
* **R-CHR-01 — Sexos:** masculino e feminino.
* **R-CHR-02 — Profissão permanente:** escolhida no Nível 1 e imutável por toda a vida.
* **R-CHR-03 — Sorteio de nascimento com piso 1:** cada um dos 8 atributos visíveis recebe um sorteio uniforme em `[1, teto]`. Teto `1` gera sempre `1`; teto `2` gera `1` ou `2`; teto `3` gera `1`, `2` ou `3`.

### 3.2 Casamento, fertilidade, velhice e morte natural

* **R-FAM-01 — Casamento entre contas diferentes,** entre personagens de sexos opostos, sempre online. Proibido entre personagens da mesma conta.
* **R-FAM-02 — Regras sociais do casamento** *(decisão v0.3, `D-08`)*:
  * **monogamia:** um cônjuge vivo por vez;
  * **divórcio:** permitido; depois dele, cada personagem espera 7 dias reais para casar de novo; os filhos não mudam de conta;
  * **viuvez:** libera novo casamento na hora;
  * **pedido e aceite:** online, com aceitar, recusar e bloquear (R-SOC-02); o pedido expira em 7 dias;
  * **antiabuso:** os dois personagens no Nível 10 ou mais, as duas contas com 7 dias ou mais e no máximo um casamento ativo entre o mesmo par de contas.
* **R-FAM-03 — Maioridade no Nível 10:** habilita parties e abre a janela reprodutiva.
* **R-FAM-04 — Marco da velhice** *(substituída na v0.3, `D-01`)*: ao resolver o Nível 10, fixa-se `Nível_Velhice = 30 + (VIT_nível10 × 5) / teto_VIT`, em divisão inteira. O marco vai de 32 a 80 em qualquer raça. *(v0.2: `VIT_nível10 × 10`, reprovada na simulação.)*
* **R-FAM-05 — Cotas de filho:** a partir do Nível 10 e **estritamente antes** do `Nível_Velhice`, o personagem ganha **1 cota a cada 5 níveis** (10, 15, 20…), com **no máximo 3 cotas acumuladas**.
  * **Caso de borda (resolvido):** como o marco é no mínimo 32, todo personagem ganha as cotas dos níveis 10, 15, 20, 25 e 30. A `D-09` deixou de existir com a nova R-FAM-04.
* **R-FAM-06 — Requisitos para gerar filho:** ambos os pais vivos, férteis, com ≥ 1 cota cada e **≥ 1 slot livre em cada conta** (o sexo é sorteado na geração).
* **R-FAM-07 — Guarda:** filhas vão para a conta da mãe; filhos, para a conta do pai.
* **R-FAM-08 — Fim da fertilidade:** ao atingir o `Nível_Velhice`, as cotas não usadas são zeradas.
* **R-FAM-09 — Morte por velhice** *(substituída na v0.3, `D-01`)*: no `n`-ésimo Level Up **acima** do `Nível_Velhice` (`n = 1, 2, 3…`), testa-se a morte com `P_morte‰ = mini(1000, 100 × n)`: 10%, 20%, 30%… e morte certa no 10º. *(v0.2: `máx(0, 1000 − 10 × VIT)`, que gerava imortais.)*
* **R-FAM-10 — Efeitos da morte:** os equipamentos voltam ao inventário da conta e o slot é liberado.

> **Nota da v0.3 — `D-01` decidida: opção (b+c).** A velhice responde a duas perguntas separadas: *quando começa* (R-FAM-04, normalizada pela raça) e *quão depressa termina* (R-FAM-09, risco que cresce 10% por nível de velhice). Medido em [`simulacao/decisoes_lab.py`](simulacao/decisoes_lab.py), 5.000 vidas por cenário:
>
> | Cenário | v0.2: imortais | v0.2: cotas | v0.3: marco | v0.3: velhice (média, máx.) | v0.3: cotas |
> |---|---|---|---|---|---|
> | Teto VIT 1 (Silvanos, Fluvianos) | 0% | 8,98 | 57,2 | 3,66 (10) | 9,44 |
> | Teto VIT 2 (Serranos, Terranos) | 72,84% | 19,11 | 56,0 | 3,70 (10) | 9,50 |
> | Teto VIT 1 + VIT-chave, Maestria 1000‰ | 36,36% | 16,35 | 75,8 | 3,68 (10) | 13,17 |
> | Teto VIT 2 + VIT-chave, Maestria 1000‰ | 100% | 28,75 | 68,0 | 3,63 (10) | 11,89 |
>
> * **Prova da META-02:** com `n = 10`, `P_morte‰ = 1000`; ninguém passa do 10º Level Up de velhice.
> * **Velhice esperada:** soma das chances de sobreviver a cada Level Up, `1 + 0,9 + 0,9×0,8 + … ≈ 3,66`. A conta cabe no quadro e bate com o lab.
> * As opções descartadas e os números delas estão em [`PENDENCIAS.md`](PENDENCIAS.md), Seção 2.

### 3.3 Genética mista, aparência e herança de Sorte

* **R-GEN-01 — Mesma genética:** se os tetos dos 8 atributos forem idênticos nos dois pais, o filho os herda.
* **R-GEN-02 — Atributo ápice:** com genéticas distintas, sorteia-se (50/50) qual genitor transmite o atributo de teto `3`.
* **R-GEN-03 — Aparência:** o filho herda o sprite racial do genitor que transmitiu o ápice. Se os dois pais têm o **mesmo atributo ápice** mas sprites diferentes, o sorteio da R-GEN-02 define o sprite mesmo assim *(esclarecimento v0.2)*.
* **R-GEN-04 — Tetos comuns:** atributos em que os pais têm o mesmo teto (`2`/`2` ou `1`/`1`) não mudam.
* **R-GEN-05 — Divergentes restantes** *(algoritmo especificado na v0.2, como proposta)*:
  1. Seja `c₂` o número de tetos 2 já fixados e `c₁` o de tetos 1.
  2. Distribuem-se `(4 − c₂)` tetos 2 e `(3 − c₁)` tetos 1 entre os atributos divergentes restantes.
  3. A distribuição é escolhida **uniformemente entre todas as distribuições válidas**, com o RNG do servidor.
  * **Viabilidade garantida:** cada pai tem só quatro tetos 2 e três tetos 1, então `c₂ ≤ 4` e `c₁ ≤ 3`, e o número de vagas restantes é exatamente `(4 − c₂) + (3 − c₁)`. O resultado sempre tem **um 3, quatro 2 e três 1 (soma 14)**.
* **R-GEN-06 — Nascimento:** os valores de Nível 1 são sorteados conforme a R-CHR-03.
* **R-GEN-07 — Herança de Sorte:**
  * forma legível: `Sorte_filho = máx(0.10, floor₀.₁((Sorte_pai + Sorte_mãe) / 4))`;
  * forma canônica (milésimos): `Sorte_filho = máx(100, ((S_pai + S_mãe) / 4) / 100 × 100)`, com divisões inteiras.
  * Exemplo: pais com 800 e 800 geram um filho com 400.

---

## 4. Atributos e raças

### 4.1 Os 9 atributos

| Sigla | Atributo | Papel |
|---|---|---|
| `FOR` | Força | Poder de ataques físicos |
| `ACE` | Acerto | Acerto corpo a corpo contra `ESQ` |
| `PRE` | Precisão | Acerto à distância, magias e habilidades contra `ESQ` |
| `INT` | Inteligência | Poder de magias e alquimia |
| `ESQ` | Esquiva | Defesa contra acertos |
| `VEL` | Velocidade de Ataque | Preenchimento da barra ATB |
| `RES` | Resistência | Mitigação de dano |
| `VIT` | Vida | HP (8.1) e marco da velhice, pela `VIT` do Nível 10 (R-FAM-04) |
| `SOR` | Sorte | Oculta, 100‰–900‰, só no servidor |

* **R-ATR-01:** os 8 atributos visíveis **nunca diminuem**. *(Na v0.2, essa propriedade causava a imortalidade; a R-FAM-09 da v0.3 não depende mais da `VIT`.)*
* **R-ATR-02 — Atributo efetivo** *(nova na v0.3, `D-02`)*: nas fórmulas de combate, cada atributo visível entra como `X_ef = 3 × nível + X`. O atributo é um **bônus sobre uma base que cresce com o nível**: com a base 3, um teto 3 rende cerca de 30% a mais que um teto 1, em vez de 3 vezes mais.

### 4.2 Matriz das 4 raças originárias

* **R-RAC-01 — Nível 1:** sorteio entre `1` e o teto (R-CHR-03).
* **R-RAC-02 — Nível 2 em diante:** sorteio entre `0` e o teto, ponderado pela Maestria (R-PRF-03).

| Raça originária | FOR | ACE | PRE | INT | ESQ | VEL | RES | VIT | Soma |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **Silvanos** *(ex-Elfos)* | 1 | 2 | **3** | 2 | 2 | 2 | 1 | 1 | 14 |
| **Serranos** *(ex-Anões)* | 2 | 2 | 1 | 2 | 1 | 1 | **3** | 2 | 14 |
| **Terranos** *(ex-Orcs)* | **3** | 2 | 2 | 1 | 1 | 1 | 2 | 2 | 14 |
| **Fluvianos** | 1 | 2 | 2 | 1 | 2 | **3** | 2 | 1 | 14 |

* **Verificado:** todas as raças têm um teto 3, quatro tetos 2 e três tetos 1.
* **Observação de lore** *(decidida na v0.4)*: as quatro raças vivem em média o mesmo (marco de 56 a 57, R-FAM-04). Nenhuma raça é longeva: o lore acompanha a regra, como pede a META-07.

---

## 5. Profissões, maestria e economia

### 5.1 Treinamento

* **R-PRF-01:** a profissão é definida no Nível 1 e não muda.
* **R-PRF-02:** todas as profissões lutam e ganham XP.
* **R-PRF-03 — Maestria `M ∈ [0, 1000]‰`:** evolui com ações do ofício e altera os pesos do sorteio de Level Up nos atributos-chave (Seção 8.5).
  * **R-PRF-04 — Treino pendente** *(decisão v0.3, `D-05`)*: offline, as ações de ofício entram no diário como o Level Up pendente (R-LVL-01). O servidor calcula a Maestria na sincronização, uma ação validada por vez:
    ```
    M = mini(1000, M + maxi(1, ((1000 - M) * 20) / 1000))
    ```
    Retorno decrescente: 500‰ em 36 ações, 900‰ em 126, 1000‰ em 225. **Lição:** sem o `maxi(1, …)`, a conta para em 951‰, porque `(1000 − 951) × 20 / 1000 = 0` na divisão inteira.

### 5.2 As 5 profissões

| Profissão | Papel tático | Ofício e treino de Maestria | Atributos-chave |
|---|---|---|---|
| **Soldado** | Linha de frente (*tank/bruiser*) | **Militar:** contratos de caça e escolta, troféus | FOR, RES, VIT, ACE |
| **Ferreiro** | Combatente pesado, quebra de RES | **Metalurgia:** forja, reparo e aprimoramento | FOR, RES, ACE |
| **Alquimista** | Artilharia elemental, *debuffs* | **Alquimia:** poções, elixires, catalisadores | INT, PRE, VEL |
| **Druida** | Suporte de party (cura, purificação) | **Herborismo:** coleta, cultivo, refino | INT, VIT, RES |
| **Comerciante** | Ágil e oportunista, uso de itens | **Comércio:** taxas menores, mais anúncios | ESQ, VEL, PRE |

* **Nota v0.3:** Soldados e Druidas com Maestria alta chegam à velhice 12 a 19 níveis depois, pela `VIT` do Nível 10 (R-FAM-04). O exemplo do "mestre Ferreiro idoso" continua sem apoio na tabela, porque o Ferreiro não pondera `VIT`.
* **Economia:** ainda não especificada (Seção 10).

---

## 6. Combate em turnos

### 6.1 Escala

* **R-PTY-01 — Níveis 1 a 9:** somente 1v1.
* **R-PTY-02 — Nível 10 em diante:** party de até 3 personagens da mesma conta, **todos com nível ≥ 10**.
* **R-PTY-03 — Slots de batalha:** 1 a 6 (até 3 aliados e até 3 inimigos), em ordem fixa.

### 6.2 Barra ATB determinística

* **R-ATB-01:** todos começam com `A = 0`. O limiar é `L = 1000`.
* **R-ATB-02:** a cada tick, cada combatente vivo soma `A += VEL_ef` (R-ATR-02).
* **R-ATB-03:** quando `A ≥ 1000`, o combatente age e `A −= 1000` (o excedente é preservado).
* **R-ATB-04 — Ação múltipla** *(decidida na v0.3, `D-04`)*: se, depois de agir, ainda `A ≥ 1000`, o combatente age de novo **no mesmo tick**, antes de passar ao próximo da fila. Assim, em `T` ticks, ele age `(T × VEL_ef) / 1000` vezes, sem exceção.
* **R-ATB-05 — Desempate:** maior saldo `A`; depois maior `VEL`; depois menor índice de slot.
* **R-ATB-06 — Implementação por eventos** *(nota v0.2, sem mudar o resultado)*: em vez de simular tick a tick (no nível 1, com `VEL = 1`, seriam 1000 ticks por turno), calcula-se `t = mín sobre os vivos de ⌈(1000 − A) / VEL⌉` e avançam-se todos os medidores em `t × VEL`. O resultado é idêntico ao tick a tick, e isso **deve ser provado por teste**.

---

## 7. Sorte (atributo oculto)

* **R-SOR-01 — Sigilo** *(substituída na v0.3, `D-07`)*: o **valor exato** da Sorte nunca sai do servidor. O cliente recebe só a **faixa**: comum (100‰–300‰), afortunado (400‰–600‰) ou abençoado (700‰–900‰), mostrada como aura e anunciada quando muda.
* **R-SOR-02 — Teste universal:** um evento ocorre se `(1000 − P‰) ≤ Sorte‰`. Ver a Seção 8.0 sobre por que isso precisa ser inteiro.
* **R-SOR-03 — Valores:** a Sorte vai de 100‰ a 900‰, em passos de 100‰. Personagens originários começam com 100‰; filhos seguem a R-GEN-07.
* **R-SOR-04 — Evolução** *(substituída na v0.3)*: a cada Level Up resolvido, o servidor sorteia se a Sorte sobe 100‰. No degrau `d` (100‰ é o degrau 1, 800‰ é o 8), a chance é `1/2^d` (tabela 8.4). A transição de 800‰ para 900‰ tem probabilidade 1/256.
* **Por que faixas e não avisos a cada subida (`D-07`):** cada subida vale +100‰; contando os avisos, o jogador descobriria o valor exato. O sigilo da Sorte é de design, não de segurança (ver a nota de projeto no início).
* **Exemplo didático:**
  * Um monstro individualizado tem `P_ind = 250‰`, então `1000 − 250 = 750`.
  * Quem tem Sorte ≥ 750‰ (na prática, 800‰ ou 900‰) recebe o item.
  * Quem tem 700‰ não recebe deste indivíduo, mas pode receber de outro com `P_ind = 350‰`, porque `650 ≤ 700`.

---

## 8. Modelo matemático didático de referência (mock do repositório MIT)

> **Propósito acadêmico:** fórmulas e tabelas abertas para estudo. Em produção, constantes, pesos e tabelas vêm do `/config/official`, que é privado.

### 8.0 Representação canônica em inteiros (NOVO v0.2 — normativo)

**R-INT-01.** Todas as grandezas fracionárias usam inteiros de escala fixa:

| Grandeza | Escala | Faixa |
|---|---|---|
| Probabilidades (`P_ocorrer`, `P_ind`, `P_morte`) | milésimos (‰) | 0–1000 |
| Sorte | milésimos | 100–900 |
| Maestria `M` | milésimos | 0–1000 |
| Taxa de acerto `T` e acumulador `C` | milésimos | 0–1000+ |

**R-INT-02.** Divisão sempre **inteira truncada**, e **multiplicações antes das divisões**.

**R-INT-03.** É proibido usar `float`, `double`, `floor()` ou `clamp()` de ponto flutuante no simulador. No GDScript, use `clampi`, `mini` e `maxi`. No Go, use somente tipos inteiros.

**R-INT-04.** É proibido iterar `map` (Go) ou depender de ordem implícita de coleções na simulação. Use listas ordenadas.

> **Por que isso importa:** em ponto flutuante, `(1 − 0.7) ≤ 0.3` resulta em **falso**, porque `1 − 0.7 = 0.30000000000000004`. Um jogador com Sorte exatamente no limiar perderia o item por erro de arredondamento. A demonstração está em [`simulacao/balance_lab.py`](simulacao/balance_lab.py).

### 8.1 Pontos de vida máximos *(substituída na v0.3, `D-02`)*

```
VIT_ef = 3 * nível + VIT          // R-ATR-02
HP_max = 10 + 2 * VIT_ef
```

*(v0.2: `HP_max = 20 + VIT * 10`, que fazia o TTK crescer com o nível.)*

### 8.2 Acumulador determinístico de acerto

```
// ATQ_ACERTO = ACE_ef (corpo a corpo) ou PRE_ef (distância/habilidade); ESQ_alvo = ESQ_ef do alvo
se ESQ_alvo == 0:
    T = 1000
senão:
    T = clampi((1000 * ATQ_ACERTO) / (ATQ_ACERTO + ESQ_alvo), 200, 1000)

C_def = C_def + T          // C_def começa em 500 no início da luta
se C_def >= 1000:  ACERTA;  C_def = C_def - 1000
senão:             ESQUIVA (dano zero)
```

* **R-HIT-01** *(decidida na v0.3, `D-04`)*: há **um `C_def` por defensor**, compartilhado por todos os atacantes e tipos de ataque. É um inteiro por combatente.
* **R-HIT-02:** o piso de 200‰ impede que um alvo seja 100% intangível.
* **R-HIT-03 — Cadência visível** *(nova na v0.3, `D-04`)*: a interface mostra se o próximo golpe contra cada alvo acerta. O cliente já roda o simulador determinístico, então esconder a cadência não protegeria nada; mostrada, ela vira decisão tática.

### 8.3 Dano com mitigação hiperbólica *(substituída na v0.3, `D-02`)*

```
ATQ_ef    = 3 * nível + ATQ                  // ATQ = FOR ou INT (R-ATR-02)
RES_ef    = 3 * nível + RES_alvo
PoderBase = 10 + 5 * (nível - 1)             // MOCK; em produção vem do tier da arma ou da habilidade
Dano      = maxi(1, (PoderBase * ATQ_ef) / (ATQ_ef + RES_ef))   // multiplica ANTES de dividir
```

* **Didática:** quando `ATQ_ef = RES_ef`, a mitigação é de 50%. Com atributos iguais, o dano é `≈ 2,5 × nível` e o HP é `≈ 8 × nível`: o nível se cancela, e o alvo cai em cerca de 3 golpes que acertam, ou 6 ações com metade de acertos.
* **Medido no lab** (ataque básico, alvo de mesmo nível de outra raça, contando as esquivas):

| Nível | v0.2: ações para derrubar (mín.–máx. entre pares de raças) | v0.3: ações para derrubar |
|---|---|---|
| 1 | 10,3–20,6 | 6,6–8,5 |
| 10 | 22,0–87,5 | 5,3–7,5 |
| 50 | 76,9–391,0 | 5,0–7,3 |
| 100 | 144,0–757,1 | 5,0–7,3 |

* ⚠ **Equilíbrio entre raças (META-05) ainda reprovado:** em duelos 1v1 sem habilidades, a diferença de vitória entre raças fica de 20 a 41 p.p. (Silvanos perdem cerca de 72% do nível 50 em diante). Isso depende das habilidades de profissão (Seção 10, item 7) e se mede de novo com o simulador real ([ADR 0017](../adr/0017-simulador-duplo-em-gdscript-e-go-com-vetores-ouro.md)).

### 8.4 Curva didática de evolução da Sorte *(substituída na v0.3, META-04)*

**Regra:** no degrau `d` (100‰ = 1, …, 800‰ = 8), a Sorte sobe se `rand_int(0, 2^d − 1) == 0`. "A chance cai pela metade a cada degrau."

| Transição (‰) | Degrau `d` | Probabilidade por Level Up | Níveis esperados |
|:-:|:-:|:-:|:-:|
| 100 → 200 | 1 | 1/2 | 2 |
| 200 → 300 | 2 | 1/4 | 4 |
| 300 → 400 | 3 | 1/8 | 8 |
| 400 → 500 | 4 | 1/16 | 16 |
| 500 → 600 | 5 | 1/32 | 32 |
| 600 → 700 | 6 | 1/64 | 64 |
| 700 → 800 | 7 | 1/128 | 128 |
| **800 → 900** | **8** | **1/256** | **256** |

* **Total esperado de 100‰ a 900‰:** 510 Level Ups (v0.2: ~1.364), muito além de uma vida de ~60 níveis: a Sorte 900‰ é **lendária**.
* **Chance exata** (programação dinâmica no lab, sem ponto flutuante): começando em 100‰, depois de 60 Level Ups, 93,75% passam de 500‰, 1,68% chegam a 800‰ e 0,07% a 900‰. Nas dinastias simuladas, de 0% a 0,25% chegam a 900‰ por geração.
* **Herança (R-GEN-07):** os filhos começam com 200‰ a 300‰ em média, e as dinastias chegam ao equilíbrio em duas gerações; o pareamento "o melhor com o melhor" quase não muda o resultado, porque a divisão por 4 corta pela metade a Sorte somada dos pais.

### 8.5 Ponderação da Maestria no Level Up

Pesos em milésimos para cada resultado `k ∈ {0, …, T}`:

```
Fora do foco da profissão:  W[k] = 1000 para todo k
Atributo-chave:             W[0] = 1000 - (800 * M) / 1000
                            W[k] = 1000 + (k * M)    para k >= 1
P(k) = W[k] / soma(W)       (sorteio inteiro: rand_int(0, soma(W)-1) contra os pesos acumulados)
```

* **Exemplo verificado:** teto 3 e `M = 1000` dão pesos `[200, 2000, 3000, 4000]`. Então `P(0) = 2,17%` e `P(3) = 43,48%`.

### 8.6 Metas de balanceamento *(valores decididos na v0.3)*

> **Lição de design:** uma fórmula só está "certa" em relação a uma meta. Defina as metas, depois ajuste as fórmulas em [`simulacao/decisoes_lab.py`](simulacao/decisoes_lab.py) até cumpri-las.

| ID | Meta | v0.2 | v0.3 |
|---|---|---|---|
| META-01 | Velhice média de **3 a 6 níveis**, máximo de 10, para todas as raças, com diferença entre raças ≤ 20% | ❌ 1,4 contra ∞ | ✅ 3,63 a 3,70, máx. 10 |
| META-02 | **0% de imortais**, garantido por construção | ❌ até 100% | ✅ prova: `P_morte‰(10) = 1000` |
| META-03 | De **4 a 8 ações** do atacante, contando as esquivas, contra alvo de mesmo nível, em qualquer nível | ❌ 10 → 757 ações | ✅ 5,0 a 8,5 |
| META-04 | Sorte 900‰ **lendária: cerca de 0,1%** dos personagens mortais | ❌ ~0,005% | ✅ 0% a 0,25% por geração |
| META-05 | Diferença de vitória entre raças ≤ **10 p.p.** em lutas simuladas | Não medido (lab: 39 p.p.) | ❌ 20 a 41 p.p.; medir de novo depois das habilidades |
| META-06 | **Uma geração a cada 4 a 6 meses** de jogo diário (D-15, Seção 8.8) | Não definido | ✅ ~5,5 meses no MOCK |
| META-07 | Cotas de filho médias por raça com diferença ≤ **20%** *(nova na v0.3)* | ❌ 8,98 contra 19,11 | ✅ 9,44 contra 9,50 |

### 8.7 Chance de drop individual (NOVO v0.3, `D-06`)

Cada item não garantido tem um intervalo inteiro `[P_min, P_max]`, e `P_ind` é sorteado uniformemente nele (R-MON-03). Com a regra da R-MON-04, a chance de um jogador tem conta fechada:

```
limiar = 1000 - Sorte
se limiar > P_max:   chance = 0
se limiar <= P_min:  chance = 1000‰
senão:               chance‰ = ((P_max - limiar + 1) * 1000) / (P_max - P_min + 1)
```

* **Exemplo:** item em `[50, 350]`. Sorte 900‰: `(251 × 1000) / 301 = 833‰`. Sorte 700‰: `169‰`. Sorte 600‰ ou menos: 0.
* **Dois botões para o designer:** a Sorte mínima que vê o item (`1000 − P_max`) e a chance com Sorte 900‰. Deles saem `P_min` e `P_max`.
* **R-MON-06 — Validação** *(nova na v0.3)*: o carregador de configuração **recusa** item com `P_max < 100` (nem a Sorte 900‰ o alcança) e **avisa** quando `P_max < 400` (só a Sorte 600‰ ou mais o vê).

### 8.8 Curva de XP e ritmo das gerações (NOVO v0.3, `D-15`)

A morte se testa por Level Up, então **o nível é o relógio da vida**: a curva de XP decide quanto tempo real um personagem vive.

```
XP_para_subir(n) = 100 * mini(n, 10)      // cresce até a maioridade e depois fica constante
```

* **Por que constante:** com uma curva exponencial, os velhos quase não sobem de nível e, na prática, não morrem; com uma linear, a velhice dura meses. Constante, a velhice e as gerações andam num ritmo previsível.
* **Sessão típica:** uma volta de 5 minutos (3 a 5 lutas e abrir o Baú); uso diário de 15 a 20 minutos.
* **Conta MOCK:** 5 lutas por volta, 3 voltas por dia, 20 XP por vitória dão 300 XP por dia. Depois do Nível 10, cada nível custa 1.000 XP, ou 3,3 dias. Uma vida de ~60 níveis tem ~50 níveis depois da maioridade: ~167 dias, ou ~5,5 meses por geração.
* **Teto da R-SYNC-05:** quem joga sem parar faz 1.200 XP por hora; o teto é o dobro disso, 2.400 XP por hora real.

---

## 9. Segurança social, privacidade e exigências das lojas (NOVO v0.2)

Os pontos abaixo são exigências de loja ou de lei. A conformidade final depende de orientação jurídica.

* **R-SOC-01 — Conteúdo de usuário.** Nomes de personagem, anúncios do mercado, pedidos de casamento e rankings exigem: filtro de termos ofensivos, **denúncia**, **bloqueio** de usuário, contato publicado e resposta a denúncias (Apple 1.2; Marco Legal dos Games e ECA Digital também exigem canal de denúncias).
* **R-SOC-02 — Bloqueio impede casamento.** Um jogador bloqueado não pode enviar pedidos de casamento nem ver anúncios de quem o bloqueou.
* **R-SOC-03 — Exclusão de conta dentro do app** (Apple 5.1.1(v); LGPD). Proposta para a genealogia:
  * os personagens da conta excluída são removidos;
  * nas fichas de cônjuges e descendentes de outras contas, o genitor vira **"Ancestral Desconhecido"** (dados pessoais anonimizados);
  * os descendentes permanecem.
* **R-SOC-04 — Sem venda de aleatoriedade.** É proibido vender, por dinheiro real ou por moeda comprada, Baús, Sorte, rerrolagens de drop, de atributos ou de genética, ou qualquer chance. Isso evita o enquadramento como caixa de recompensa (ECA Digital, Lei 15.211/2025).
* **R-SOC-05 — Chat:** fora do escopo do lançamento. Se for adicionado, precisa seguir as restrições do ECA Digital para menores.
* **R-SOC-06 — Privacidade:** minimização de dados, política de privacidade e base legal para a telemetria (LGPD).

---

## 10. Sistemas ainda não especificados (backlog do GDD)

1. Loop central: sessão típica decidida na v0.3 (Seção 8.8); falta o loop semanal.
2. ~~Curva de XP por nível~~ — forma MOCK definida na Seção 8.8 (v0.3); faltam o XP por luta e por missão.
3. Economia: moeda, fontes, drenos, taxas do mercado, durabilidade e reparo.
4. Itens e equipamento: tiers, slots e escala do `PoderBase` (ligado à `D-02`).
5. Bestiário, biomas, missões e chefes.
6. Ofícios: receitas, resultados e evolução da Maestria (inclusive offline, `D-05`).
7. Habilidades de profissão (custo, `PoderBase`, efeitos).
8. Monetização: direção decidida na v0.3 (`D-16`: gratuito, cosméticos de compra direta e pacote de apoiador); falta o catálogo.
9. Onboarding e tutorial; acessibilidade; localização.
10. Telemetria e KPIs.
11. Interface do Baú de Sincronização e da tela de "resolução de Level Ups" (momento de suspense: morte, Sorte, ganhos).

---

## 11. Decisões de design

As decisões da v0.3 foram tomadas pelo autor na sessão 2026-12-11-03 (respostas no [log](../sessoes/2026-12-11-03-pendencias-do-gdd.md); análise com opções, prós, contras e cálculos em [`PENDENCIAS.md`](PENDENCIAS.md)).

| ID | Decisão | Situação na v0.3 |
|---|---|---|
| D-01 | Modelo de longevidade e morte | ✅ (b+c): marco normalizado e risco crescente — R-FAM-04, R-FAM-09 |
| D-02 | Escala de dano e HP (TTK) | ✅ atributo como bônus sobre base por nível — R-ATR-02, 8.1, 8.3 |
| D-04 | Regras finas do combate | ✅ ação múltipla, um acumulador por defensor, cadência visível — R-ATB-04, R-HIT-01, R-HIT-03 |
| D-05 | Maestria evolui offline? | ✅ treino pendente, resolvido na sincronização — R-PRF-04 |
| D-06 | Distribuição `F_item` e itens inalcançáveis | ✅ intervalo uniforme e validação — 8.7, R-MON-06 |
| D-07 | Pistas qualitativas da Sorte | ✅ três faixas visíveis — R-SOR-01 |
| D-08 | Regras sociais do casamento | ✅ R-FAM-02 |
| D-09 | Cota do nível 10 quando `VIT₁₀ = 1` | ✅ deixou de existir com a nova R-FAM-04 |
| D-10 | Janela única por conta ou fusão de diários | ✅ fusão de diários — R-SYNC-03; regras em D-17 |
| D-11 | XP excedente após morte retroativa | ✅ perde-se, com explicação na tela — R-LVL-03 |
| D-12 | Criação de personagens originários | ✅ livre enquanto houver vaga — R-ACC-02 |
| D-13 | Público-alvo e classificação indicativa | ⏳ 18+ provisório; falta a leitura jurídica com fontes conferidas |
| D-14 | Licença de assets, nome e marca | ✅ CC BY-NC 4.0 ([ADR 0022](../adr/0022-assets-nome-e-marca-sob-cc-by-nc-4-0.md)) |
| D-15 | Duração de sessão típica | ✅ volta de 5 min, XP constante após o Nível 10 — 8.8 |
| D-16 | Modelo de monetização | ✅ gratuito, cosméticos de compra direta e pacote de apoiador |
| D-17 | Regras da fusão de diários | ✅ ordem de chegada, soma do que comuta, custódia por janela, 2 janelas e teto da conta — R-SYNC-03, R-SYNC-05, R-SYNC-08 a R-SYNC-10 (v0.4) |

*(D-03 não é usada: foi fundida à D-01.)*

---

## 12. Resumo da arquitetura de repositório

Ver o [Guia de Arquitetura](ARQUITETURA.md), Seção 9. Em resumo:

| Pasta | Licença | Conteúdo | Situação |
|---|---|---|---|
| `server/` | MIT | Servidor em Go ([ADR 0014](../adr/0014-servidor-em-go-e-cliente-em-godot.md)) | Criada |
| `client/` | MIT | Cliente Godot em GDScript ([ADR 0014](../adr/0014-servidor-em-go-e-cliente-em-godot.md)) | Criada |
| `docs/design/` | CC BY 4.0 (textos) | Este GDD, o guia de arquitetura e a simulação de balanceamento | Criada |
| `shared-sim/` | MIT | Especificação e vetores-ouro do simulador ([ADR 0017](../adr/0017-simulador-duplo-em-gdscript-e-go-com-vetores-ouro.md)) | A criar |
| `config/mock/` | MIT | Valores didáticos | A criar |
| `config/official/` | **Fora do repositório público** | Valores reais | Repositório privado ou cofre de segredos |
| `assets/` | **CC BY-NC 4.0** ([ADR 0022](../adr/0022-assets-nome-e-marca-sob-cc-by-nc-4-0.md)) | Arte e áudio | A criar |
