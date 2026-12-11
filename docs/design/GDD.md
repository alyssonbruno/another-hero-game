# Game Design Document (GDD) — Projeto RPG Mobile (Título Provisório)

> **Versão:** 0.2 (rascunho revisado) — 11/12/2026
> **Plataformas-alvo:** Android (Google Play) e iOS (App Store)
> **Duplo propósito:** produto comercial **e** estudo de caso em cursos de Game Design e desenvolvimento de jogos.

## Histórico de versões

| Versão | Mudanças |
|---|---|
| 0.1 | Versão original do autor. |
| 0.2 | 1. **IDs de regra** (`R-XXX-nn`) para rastrear regra → teste → código. 2. **Forma canônica em inteiros** de todas as fórmulas (Seção 8). 3. Ambiguidades resolvidas como **proposta** ou abertas como **decisão pendente** (`D-nn`). 4. Problemas encontrados na simulação marcados com **⚠ REPROVADO NA SIMULAÇÃO** (detalhes nas anotações da revisão, no [log da sessão 2026-12-11-01](../sessoes/2026-12-11-01-fundacao-do-jogo.md)). 5. Novas seções: 8.6 (metas de balanceamento), 9 (segurança social e lojas), 10 (sistemas a especificar), 11 (decisões pendentes). **Nenhuma regra de design do autor foi removida.** As regras reprovadas continuam no texto, marcadas, até a decisão do autor. |

### Convenções deste documento

* **`R-XXX-nn`** — regra normativa. Testes automatizados devem citar o ID da regra que verificam.
* **`D-nn`** — decisão de design pendente (lista na Seção 11).
* **⚠** — regra com problema conhecido.
* **Notação:** o texto usa decimais (`0.10`, `25%`) para facilitar a leitura. **A implementação usa somente inteiros**, conforme a Seção 8.0.

> **Nota de projeto e uso didático:** este jogo foi concebido para servir como estudo de caso e exemplo prático em cursos de **Game Design**. Por isso, a arquitetura de sistemas, a modelagem matemática e a documentação priorizam a **clareza didática**.
>
> * **Licença do código:** MIT. **Assets** (arte, áudio), **nome e marca**: licença separada — ver `D-14`.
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
* **Público e classificação indicativa:** **`D-13`** (pendente). Essa decisão afeta as obrigações do ECA Digital (Seção 9).
* **Roadmap pós-lançamento:** Guildas, PvP e Luta por Território.

---

## 2. Arquitetura offline × online, determinismo e individualização

### 2.1 Sincronização e limite offline

* **R-SYNC-01 — Janela offline de 72h (bloqueio suave).** O cliente permite jogar offline por até 72 horas **medidas pelo relógio do servidor** a partir da última sincronização válida (v0.2: o relógio do aparelho não é confiável). Ao atingir o limite, ativa-se o **bloqueio suave**: ganho de XP e drops e início de novas batalhas ficam pausados até a sincronização. Menus, inventário e fichas continuam acessíveis.
  * Para impor o bloqueio sem internet, o cliente usa um **token de janela offline assinado pelo servidor** (contendo início, validade e semente de encontros) e um relógio monotônico local. Detalhes no Guia de Arquitetura.
* **R-SYNC-02 — Autoridade final do servidor.** Todo progresso offline é uma **proposta auditável**. O resultado definitivo só existe depois da validação online.
* **R-SYNC-03 — Janela única por conta.** *(proposta v0.2)* Cada conta tem **no máximo uma janela offline ativa**. Abrir uma nova janela em outro aparelho invalida a anterior. O diário não sincronizado do aparelho antigo é descartado, com aviso explícito ao jogador. **`D-10`** decide entre essa regra e uma regra de fusão.
* **R-SYNC-04 — Encontros verificáveis.** *(proposta v0.2)* Os encontros offline **não são escolhidos livremente pelo cliente**. Eles derivam de forma determinística de `(semente_da_janela, mapa, contador_de_passos)`, e o servidor regera a sequência para conferir.
* **R-SYNC-05 — Orçamento de tempo.** *(proposta v0.2)* A soma das durações mínimas plausíveis das lutas de um lote não pode exceder o tempo real decorrido (pelo relógio do servidor). Há um teto de XP por hora real (valor no `/config`).
* **R-SYNC-06 — Versão do simulador.** *(proposta v0.2)* Cada batalha registra a `sim_version` usada. O servidor re-simula com a **mesma versão** e mantém ao menos a versão anterior durante uma janela de transição.
* **R-SYNC-07 — Lote atômico.** *(proposta v0.2)* Um lote de sincronização é aceito ou rejeitado **por inteiro**. Fraude comprovada rejeita o lote e registra o caso para análise.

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
* **R-MON-02 — Drops garantidos imediatos.** Ao vencer offline, o jogador recebe no inventário local apenas os drops com `P_ocorrer = 1000‰`.
* **R-MON-03 — Individualização na sincronização.** Para cada monstro derrotado e validado, o servidor sorteia a chance individual `P_ind` de cada item não garantido, a partir da distribuição `F_item` da tabela de drop (ver `D-06`).
* **R-MON-04 — Teste de Sorte do drop.** O item é concedido se `(1000 − P_ind) ≤ Sorte` (em milésimos; Seção 8.0). Os itens aprovados vão para o **Baú de Sincronização**.
* **Nota de design (v0.2):** a chance efetiva de drop é `Pr[P_ind ≥ 1000 − Sorte]`. Portanto, quem realmente controla a raridade é a **distribuição `F_item`**. Com Sorte máxima de 900‰, um item cujo `P_ind` nunca passa de 100‰ **jamais cai para ninguém**. Confirme se isso é intencional (`D-06`).
* **R-MON-05 — Elites só online.** Variações nos atributos de combate dos monstros (variantes de elite) ocorrem apenas em encontros iniciados no modo online.

### 2.4 Level Up offline (resolução tardia)

* **R-LVL-01 — Level Up pendente.** Ao atingir o XP de um novo nível offline, o personagem recebe a marca **Level Up Pendente** e continua acumulando XP. **Os atributos não mudam offline.** As lutas seguintes usam os atributos atuais.
* **R-LVL-02 — Resolução sequencial.** Na sincronização, o servidor processa cada nível pendente **nesta ordem**:
  1. ganhos de atributos (ponderados pela Maestria);
  2. teste de evolução da Sorte;
  3. no Nível 10, fixação do marco da velhice;
  4. se o personagem estiver na velhice, teste de morte.
* **R-LVL-03 — Morte retroativa.** Se o personagem morrer num nível pendente, as lutas do lote **continuam válidas** (foram travadas com os atributos da época). Os níveis seguintes são descartados. O XP excedente é perdido (`D-11`).

---

## 3. Personagens, conta e sistema de família

### 3.1 Conta, nascimento e profissão

* **R-ACC-01 — Limite da conta:** até **9 personagens** simultâneos (até 3 parties de 3).
* **R-ACC-02 — Personagens originários:** **`D-12`** (pendente). É preciso definir quantos personagens de raça originária podem ser criados e quando. Se a criação for ilimitada, casamento e herança perdem o valor estratégico.
* **R-CHR-01 — Sexos:** masculino e feminino.
* **R-CHR-02 — Profissão permanente:** escolhida no Nível 1 e imutável por toda a vida.
* **R-CHR-03 — Sorteio de nascimento com piso 1:** cada um dos 8 atributos visíveis recebe um sorteio uniforme em `[1, teto]`. Teto `1` gera sempre `1`; teto `2` gera `1` ou `2`; teto `3` gera `1`, `2` ou `3`.

### 3.2 Casamento, fertilidade, velhice e morte natural

* **R-FAM-01 — Casamento entre contas diferentes,** entre personagens de sexos opostos, sempre online. Proibido entre personagens da mesma conta.
* **R-FAM-02 — Regras sociais do casamento:** **`D-08`** (pendente). Falta definir:
  * monogamia;
  * divórcio;
  * viuvez e novo casamento;
  * fluxo de pedido e aceite (com opção de recusar e bloquear; Seção 9);
  * nível mínimo e idade mínima da conta (antiabuso de contas secundárias).
* **R-FAM-03 — Maioridade no Nível 10:** habilita parties e abre a janela reprodutiva.
* **R-FAM-04 — Marco da velhice:** ao resolver o Nível 10, fixa-se `Nível_Velhice = VIT_nível10 × 10`. ⚠ **REPROVADO NA SIMULAÇÃO** junto com a R-FAM-09 (ver nota abaixo).
* **R-FAM-05 — Cotas de filho:** a partir do Nível 10 e **estritamente antes** do `Nível_Velhice`, o personagem ganha **1 cota a cada 5 níveis** (10, 15, 20…), com **no máximo 3 cotas acumuladas**.
  * **Caso de borda:** com `VIT_nível10 = 1`, a velhice começa no nível 10 e o personagem nunca ganha cotas (0,15% dos personagens de teto VIT 1). **`D-09`**: conceder ou não a cota do nível 10 nesse caso.
* **R-FAM-06 — Requisitos para gerar filho:** ambos os pais vivos, férteis, com ≥ 1 cota cada e **≥ 1 slot livre em cada conta** (o sexo é sorteado na geração).
* **R-FAM-07 — Guarda:** filhas vão para a conta da mãe; filhos, para a conta do pai.
* **R-FAM-08 — Fim da fertilidade:** ao atingir o `Nível_Velhice`, as cotas não usadas são zeradas.
* **R-FAM-09 — Morte por velhice:** a cada Level Up **acima** do `Nível_Velhice`, testa-se a morte com `P_morte = 1 − VIT/100` (forma inteira: `P_morte‰ = máx(0, 1000 − 10 × VIT)`).
* **R-FAM-10 — Efeitos da morte:** os equipamentos voltam ao inventário da conta e o slot é liberado.

> **⚠ Nota da revisão — R-FAM-04 e R-FAM-09 (simulação com 20.000 vidas por cenário):**
>
> | Cenário | Imortais (VIT ≥ 100 na velhice) | Níveis vividos na velhice (mortais) |
> |---|---|---|
> | Teto VIT 1 (Silvanos, Fluvianos) | 0% | 1,43 |
> | Teto VIT 2 (Serranos, Terranos) | **73%** | 3,63 |
> | Teto VIT 2 + Soldado/Druida Grão-Mestre | **100%** | — |
>
> **Causa:** no teto 2, a VIT cresce em média 1 por nível, então `VIT ≈ nível` e, ao chegar a velhice (~nível 105), a VIT já passou de 100. No teto 1, a VIT cresce 0,5 por nível, e na velhice (~nível 55) ela vale ~28, o que dá 72% de morte por nível.
>
> **Efeitos:** assimetria racial, slots que nunca se liberam (o ciclo geracional trava) e Sorte 0,90 acessível apenas a imortais.
>
> **Opções para `D-01`:**
> * (a) atributo separado de Longevidade;
> * (b) risco que cresce com os anos de velhice, que a VIT apenas desacelera e nunca zera;
> * (c) normalizar por `VIT / teto_racial`.
>
> Validar a opção escolhida contra as metas da Seção 8.6.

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
| `VIT` | Vida | HP, marco da velhice, mortalidade ⚠ (ver nota da Seção 3.2: a `VIT` acumula três funções) |
| `SOR` | Sorte | Oculta, 100‰–900‰, só no servidor |

* **R-ATR-01:** os 8 atributos visíveis **nunca diminuem** (essa propriedade é a causa da imortalidade descrita em 3.2).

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
* **Observação de lore:** os Silvanos, arquétipo de raça longeva, são hoje os de vida mais curta (teto VIT 1).

---

## 5. Profissões, maestria e economia

### 5.1 Treinamento

* **R-PRF-01:** a profissão é definida no Nível 1 e não muda.
* **R-PRF-02:** todas as profissões lutam e ganham XP.
* **R-PRF-03 — Maestria `M ∈ [0, 1000]‰`:** evolui com ações do ofício e altera os pesos do sorteio de Level Up nos atributos-chave (Seção 8.5).
  * **`D-05`:** a Maestria evolui offline? Se sim, as ações de ofício também precisam ser determinísticas e auditáveis.

### 5.2 As 5 profissões

| Profissão | Papel tático | Ofício e treino de Maestria | Atributos-chave |
|---|---|---|---|
| **Soldado** | Linha de frente (*tank/bruiser*) | **Militar:** contratos de caça e escolta, troféus | FOR, RES, VIT, ACE |
| **Ferreiro** | Combatente pesado, quebra de RES | **Metalurgia:** forja, reparo e aprimoramento | FOR, RES, ACE |
| **Alquimista** | Artilharia elemental, *debuffs* | **Alquimia:** poções, elixires, catalisadores | INT, PRE, VEL |
| **Druida** | Suporte de party (cura, purificação) | **Herborismo:** coleta, cultivo, refino | INT, VIT, RES |
| **Comerciante** | Ágil e oportunista, uso de itens | **Comércio:** taxas menores, mais anúncios | ESQ, VEL, PRE |

* **Nota v0.2:** como a `VIT` controla a longevidade, Soldados e Druidas vivem sistematicamente mais. O exemplo do "mestre Ferreiro idoso" contradiz a tabela, porque o Ferreiro não pondera `VIT`.
* **Economia:** ainda não especificada (Seção 10).

---

## 6. Combate em turnos

### 6.1 Escala

* **R-PTY-01 — Níveis 1 a 9:** somente 1v1.
* **R-PTY-02 — Nível 10 em diante:** party de até 3 personagens da mesma conta, **todos com nível ≥ 10**.
* **R-PTY-03 — Slots de batalha:** 1 a 6 (até 3 aliados e até 3 inimigos), em ordem fixa.

### 6.2 Barra ATB determinística

* **R-ATB-01:** todos começam com `A = 0`. O limiar é `L = 1000`.
* **R-ATB-02:** a cada tick, cada combatente vivo soma `A += VEL`.
* **R-ATB-03:** quando `A ≥ 1000`, o combatente age e `A −= 1000` (o excedente é preservado).
* **R-ATB-04 — Ação múltipla** *(esclarecimento v0.2, proposta)*: se, depois de agir, ainda `A ≥ 1000`, o combatente age de novo **no mesmo tick**, antes de passar ao próximo da fila. **`D-04`** decide se isso fica ou se há limite de uma ação por tick.
* **R-ATB-05 — Desempate:** maior saldo `A`; depois maior `VEL`; depois menor índice de slot.
* **R-ATB-06 — Implementação por eventos** *(nota v0.2, sem mudar o resultado)*: em vez de simular tick a tick (no nível 1, com `VEL = 1`, seriam 1000 ticks por turno), calcula-se `t = mín sobre os vivos de ⌈(1000 − A) / VEL⌉` e avançam-se todos os medidores em `t × VEL`. O resultado é idêntico ao tick a tick, e isso **deve ser provado por teste**.

---

## 7. Sorte (atributo oculto)

* **R-SOR-01 — Sigilo:** a Sorte nunca é exibida nem enviada ao cliente.
* **R-SOR-02 — Teste universal:** um evento ocorre se `(1000 − P‰) ≤ Sorte‰`. Ver a Seção 8.0 sobre por que isso precisa ser inteiro.
* **R-SOR-03 — Valores:** a Sorte vai de 100‰ a 900‰, em passos de 100‰. Personagens originários começam com 100‰; filhos seguem a R-GEN-07.
* **R-SOR-04 — Evolução:** a cada Level Up resolvido, o servidor sorteia se a Sorte sobe 100‰ (tabela 8.4). A transição de 800‰ para 900‰ tem probabilidade 1/1000.
* **`D-07`:** dar ou não **pistas qualitativas** ao jogador (por exemplo, um título ou aura por faixa de Sorte). Sem nenhum retorno, a mecânica pode parecer arbitrária.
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

### 8.1 Pontos de vida máximos

```
HP_max = 20 + VIT * 10
```

⚠ Combinado com a 8.3, o TTK cresce linearmente com o nível (ver 8.6 e `D-02`).

### 8.2 Acumulador determinístico de acerto

```
// ATQ_ACERTO = ACE (corpo a corpo) ou PRE (distância/habilidade)
se ESQ_alvo == 0:
    T = 1000
senão:
    T = clampi((1000 * ATQ_ACERTO) / (ATQ_ACERTO + ESQ_alvo), 200, 1000)

C_def = C_def + T          // C_def começa em 500 no início da luta
se C_def >= 1000:  ACERTA;  C_def = C_def - 1000
senão:             ESQUIVA (dano zero)
```

* **R-HIT-01** *(esclarecimento v0.2, proposta)*: há **um `C_def` por defensor**, compartilhado por todos os atacantes e tipos de ataque (`D-04`).
* **R-HIT-02:** o piso de 200‰ impede que um alvo seja 100% intangível.
* **Nota de design:** a cadência é previsível. Decidir se ela é exibida ao jogador como informação tática (`D-04`).

### 8.3 Dano com mitigação hiperbólica

```
Dano = maxi(1, (PoderBase * ATQ) / (ATQ + RES_alvo))   // ATQ = FOR ou INT; multiplica ANTES de dividir
```

* **Didática:** quando `ATQ = RES`, a mitigação é de 50%. Dobrar a `RES` reduz o dano suavemente, e o piso é 1.
* ⚠ **REPROVADO NA SIMULAÇÃO (TTK):** o dano nunca passa de `PoderBase`, mas o HP cresce sem limite. Com ataque básico e `FOR = RES`:

| Nível | Golpes para derrubar (teto VIT 1) | Golpes para derrubar (teto VIT 2) |
|---|---|---|
| 1 | 6 | 7 |
| 50 | 55 | 105 |
| 100 | **105** | **205** |

  Opções para `D-02`:
  * dano que escala com o atributo, por exemplo `(PoderBase * ATQ * ATQ) / ((ATQ + RES) * D)`;
  * `PoderBase` crescendo por tier de arma e nível;
  * HP normalizado.

### 8.4 Curva didática de evolução da Sorte

| Transição (‰) | Probabilidade por Level Up | Fração | Níveis esperados |
|:-:|:-:|:-:|:-:|
| 100 → 200 | 50,0% | 1/2 | ~2 |
| 200 → 300 | 25,0% | 1/4 | ~4 |
| 300 → 400 | 12,5% | 1/8 | ~8 |
| 400 → 500 | 6,0% | 3/50 | ~17 |
| 500 → 600 | 3,0% | 3/100 | ~33 |
| 600 → 700 | 1,0% | 1/100 | ~100 |
| 700 → 800 | 0,5% | 1/200 | ~200 |
| **800 → 900** | **0,1%** | **1/1000** | **~1000** |

* **Total esperado de 100‰ a 900‰:** ~1.364 Level Ups. Com a regra atual de velhice, só personagens imortais chegam lá (ver 3.2).
* **Forma inteira do sorteio:** a Sorte sobe se `rand_int(0, 999_999) < p_ppm`, com `p_ppm` em partes por milhão (por exemplo, 6% = 60.000 ppm).

### 8.5 Ponderação da Maestria no Level Up

Pesos em milésimos para cada resultado `k ∈ {0, …, T}`:

```
Fora do foco da profissão:  W[k] = 1000 para todo k
Atributo-chave:             W[0] = 1000 - (800 * M) / 1000
                            W[k] = 1000 + (k * M)    para k >= 1
P(k) = W[k] / soma(W)       (sorteio inteiro: rand_int(0, soma(W)-1) contra os pesos acumulados)
```

* **Exemplo verificado:** teto 3 e `M = 1000` dão pesos `[200, 2000, 3000, 4000]`. Então `P(0) = 2,17%` e `P(3) = 43,48%`.

### 8.6 Metas de balanceamento (NOVO v0.2 — PROPOSTA para aprovação do autor)

> **Lição de design:** uma fórmula só está "certa" em relação a uma meta. Defina as metas, depois ajuste as fórmulas em [`simulacao/balance_lab.py`](simulacao/balance_lab.py) até cumpri-las.

| ID | Meta (proposta — valores a definir pelo autor) | Status da v0.1 |
|---|---|---|
| META-01 | Vida após a velhice entre **X e Y níveis** para todas as raças, com diferença entre raças ≤ 20% | ❌ 1,4 contra ∞ |
| META-02 | **0% de imortais** | ❌ até 100% |
| META-03 | TTK de **4 a 8 turnos** contra inimigo de mesmo nível, em qualquer nível | ❌ 6 → 205 golpes |
| META-04 | Sorte 900‰ alcançável por **≤ N%** dos personagens mortais, sem exigir imortalidade | ❌ 0,005% (teto 1) |
| META-05 | Escolha de raça sem opção dominante: diferença de taxa de vitória entre raças ≤ X% em lutas simuladas | Não medido |
| META-06 | Duração de sessão típica: **D-15** | Não definido |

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

1. Loop central e sessão típica (5 min / 30 min / semana).
2. Curva de XP por nível (necessária para R-SYNC-05 e para estimar tempo real).
3. Economia: moeda, fontes, drenos, taxas do mercado, durabilidade e reparo.
4. Itens e equipamento: tiers, slots e escala do `PoderBase` (ligado à `D-02`).
5. Bestiário, biomas, missões e chefes.
6. Ofícios: receitas, resultados e evolução da Maestria (inclusive offline, `D-05`).
7. Habilidades de profissão (custo, `PoderBase`, efeitos).
8. Monetização (`D-16`).
9. Onboarding e tutorial; acessibilidade; localização.
10. Telemetria e KPIs.
11. Interface do Baú de Sincronização e da tela de "resolução de Level Ups" (momento de suspense: morte, Sorte, ganhos).

---

## 11. Decisões de design pendentes

| ID | Decisão | Opções / referência |
|---|---|---|
| D-01 | Modelo de longevidade e morte | (a) Longevidade separada, (b) risco crescente, (c) normalização racial — Seção 3.2 |
| D-02 | Escala de dano e HP (TTK) | Dano quadrático, `PoderBase` por tier, HP normalizado — Seção 8.3 |
| D-04 | Regras finas do combate | Ações múltiplas por tick, acumulador compartilhado, exibir cadência — Seções 6.2 e 8.2 |
| D-05 | Maestria evolui offline? | Seção 5.1 |
| D-06 | Distribuição `F_item` de `P_ind` e itens inalcançáveis | Seção 2.3 |
| D-07 | Pistas qualitativas da Sorte | Seção 7 |
| D-08 | Regras sociais do casamento | Seção 3.2 |
| D-09 | Cota do nível 10 quando `VIT₁₀ = 1` | Seção 3.2 |
| D-10 | Janela única por conta ou fusão de diários | Seção 2.1 |
| D-11 | XP excedente após morte retroativa | Seção 2.4 |
| D-12 | Criação de personagens originários | Seção 3.1 |
| D-13 | Público-alvo e classificação indicativa | Seções 1 e 9 |
| D-14 | Licença de assets, nome e marca | Nota inicial |
| D-15 | Duração de sessão típica | Seção 8.6 |
| D-16 | Modelo de monetização | Seções 9 e 10 |

*(D-03 não é usada: foi fundida à D-01.)*

---

## 12. Resumo da arquitetura de repositório

Ver o [Guia de Arquitetura](ARQUITETURA.md), Seção 9. Em resumo:

| Pasta | Licença | Conteúdo | Situação |
|---|---|---|---|
| `server/` | MIT | Servidor em Go ([ADR 0014](../adr/0014-servidor-em-go-e-cliente-em-godot.md)) | Criada |
| `client/` | MIT | Cliente Godot em GDScript ([ADR 0014](../adr/0014-servidor-em-go-e-cliente-em-godot.md)) | Criada |
| `docs/design/` | CC BY 4.0 (textos) | Este GDD, o guia de arquitetura e a simulação de balanceamento | Criada |
| `shared-sim/` | MIT | Especificação e vetores-ouro do simulador | Depende da dúvida A1 |
| `config/mock/` | MIT | Valores didáticos | A criar |
| `config/official/` | **Fora do repositório público** | Valores reais | Repositório privado ou cofre de segredos |
| `assets/` | **Licença separada** (`D-14`) | Arte e áudio | A criar, depois da `D-14` |
