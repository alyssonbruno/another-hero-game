# Análise das decisões pendentes — GDD v0.2 e Guia de Arquitetura v0.2

> **Sessão:** [2026-12-11-03](../sessoes/2026-12-11-03-pendencias-do-gdd.md). **Situação:** analisada
> e decidida. Este documento guarda a análise como foi apresentada ao autor; o que vale está no
> [GDD](GDD.md) v0.3 (Seção 11), no [guia de arquitetura](ARQUITETURA.md) v0.3 e nas ADRs 0017 a
> 0022. As respostas do autor, com as palavras dele, estão no log da sessão.
>
> **Números:** vêm de [`simulacao/decisoes_lab.py`](simulacao/decisoes_lab.py) (semente 42,
> valores MOCK). A saída completa está em
> [`simulacao/decisoes_resultados.txt`](simulacao/decisoes_resultados.txt). Para refazer:
> `uv run python docs/design/simulacao/decisoes_lab.py`.

## Como ler

Cada pendência tem quatro partes: o **problema**, as **opções** com prós e contras, o **cálculo**
na forma inteira que o código vai usar (GDD, Seção 8.0) e a **recomendação**. A recomendação
segue um critério só: a regra mais fácil de explicar numa aula, de implementar igual no Go e no
GDScript e de provar com um teste.

A ordem segue as dependências: primeiro as metas, porque uma fórmula só está "certa" em relação a
uma meta; depois as regras que as metas julgam; por fim as decisões de produto e de arquitetura.

## Resumo das recomendações

| ID | Recomendação | Depende de | Decisão do autor |
|---|---|---|---|
| Metas 8.6 | Valores abaixo; nova META-07 (cotas iguais entre raças) | — | Aceitas, com a META-04 mais rara: Sorte 900‰ para ~0,1% (tabela `1/2^d`) |
| D-01 | (b+c): marco normalizado pela raça e risco que cresce 10% por nível de velhice | Metas | Como recomendado |
| D-02 | (4) atributo como bônus sobre uma base que cresce com o nível | Metas | Como recomendado |
| D-04 | Manter as três regras propostas e exibir a cadência | D-02 | Como recomendado |
| D-05 | Treino de ofício offline, resolvido na sincronização, com retorno decrescente | — | Como recomendado |
| D-06 | Intervalo uniforme inteiro por item, com conta fechada e validação na configuração | D-01 (Sorte típica) | Como recomendado |
| D-07 | Três faixas de Sorte visíveis, sem o valor exato | D-06 | Como recomendado |
| D-08 | Monogamia, divórcio com espera, viuvez livre, pedido e aceite, conta com 7 dias | — | Como recomendado |
| D-09 | Some com a D-01 recomendada; senão, conceder a cota do nível 10 | D-01 | Sumiu com a D-01 |
| D-10 | Manter a janela única por conta | — | **Fusão de diários** (regras na nova D-17) |
| D-11 | Manter: o XP excedente se perde, e a tela explica | — | Como recomendado |
| D-12 | 3 originários na criação; outro só com menos de 3 vivos | — | **Livre enquanto houver vaga** |
| D-13 | 18+ no lançamento, depois de ler a lei com fonte conferida | Leitura jurídica | 18+ provisório, depois da leitura |
| D-14 | Nome, marca e arte final reservados; arte didática em CC BY 4.0 | ADR nova | **Arte, áudio, nome e marca em CC BY-NC 4.0** (ADR 0022) |
| D-15 | Volta de 5 min; XP por nível constante depois do nível 10 | D-01 | Como recomendado |
| D-16 | Gratuito, com cosméticos de compra direta e um pacote de apoiador | D-13 | Como recomendado |
| A1 a A5 | Manter as recomendações do [guia de arquitetura](ARQUITETURA.md), Seção 8 | — | A1 e A3 como recomendado; **A2 portável entre AWS e Magalu Cloud; A4 todo áudio no GCP; A5 gRPC com protobuf** (ADRs 0017 a 0021) |

---

## 1. Metas de balanceamento (Seção 8.6)

**Problema.** As metas estão sem valores. Sem eles, não dá para dizer se D-01 e D-02 estão certas.

| ID | Valor proposto | Medida no lab | Com a recomendação |
|---|---|---|---|
| META-01 | Velhice média de **3 a 6 níveis**, com máximo garantido de 10; diferença entre raças ≤ 20% | Parte 1 | 3,63 a 3,70 níveis, máximo 10 ✅ |
| META-02 | **0% de imortais**, garantido por construção (não por estatística) | Parte 1 | 0%, e a fórmula prova ✅ |
| META-03 | **4 a 8 ações** do atacante, contando as esquivas, contra alvo de mesmo nível | Parte 3 | 5,0 a 8,5 em todos os níveis e pares ✅ |
| META-04 | Sorte 900‰ para **cerca de 1%** dos personagens mortais | Parte 2 | 0,3% a 1,1% com a tabela linear K=6 ✅ |
| META-05 | Diferença de vitória entre raças ≤ **10 p.p.** em duelos simulados | Parte 3 | 20 a 40 p.p. ❌ (ver D-02) |
| META-06 | Sessão típica: ver D-15 | — | — |
| **META-07** *(nova)* | Cotas de filho médias por raça com diferença ≤ 20% | Parte 1 | 9,44 contra 9,50 ✅ (v0.1: 8,98 contra 19,11) |

- **Por que a META-07.** Na v0.1, as raças de teto VIT 2 têm o dobro de cotas de filho das de
  teto 1. Isso decide quem povoa o servidor, e nenhuma meta media.
- **Por que "ações" na META-03, e não "golpes".** O acumulador de acerto (8.2) faz o atacante
  errar cerca de metade das vezes quando ACE = ESQ. O jogador sente as ações, não os golpes que
  acertam.
- **Lição para a aula:** META-02 pode ser garantida por uma prova de uma linha, e uma prova vale
  mais que mil simulações. As outras metas só a simulação mede.

---

## 2. D-01 — Longevidade e morte

**Problema.** Na v0.1, a VIT nunca diminui e o risco de morte é `1000 − 10 × VIT`. Quem chega à
velhice com VIT ≥ 100 vira imortal: 73% dos personagens de teto VIT 2 e 100% dos Soldados e
Druidas de teto 2 com Maestria máxima. O marco da velhice também dobra entre as raças (55 contra
105 níveis).

**A ideia que organiza as opções:** a velhice responde a duas perguntas. *Quando começa?* (o
marco) e *quão depressa termina?* (o risco). A v0.1 usa a VIT para as duas.

| Opção | Quando começa | Quão depressa termina | Prós | Contras |
|---|---|---|---|---|
| v0.1 (atual) | `VIT₁₀ × 10` | `máx(0, 1000 − 10 × VIT)` | Uma regra só | Imortais; raças desiguais |
| (a) Longevidade separada | `30 + 5 × LON`, LON de 1 a 10 | `mín(1000, 100 × n)` | Tira uma função da VIT | Um 10º atributo, que pede regra de genética nova (a soma 14 é de 8 atributos) |
| (b) Risco crescente | `VIT₁₀ × 10` | `mín(1000, 200 × n × 100 / (100 + VIT))` | Acaba com os imortais | Mantém o marco e as cotas desiguais entre raças |
| (c) Normalização racial | `VIT₁₀ × 10 / teto` | `máx(0, 1000 − 10 × VIT / teto)` | Iguala as raças comuns | 36% de imortais entre Soldados e Druidas de teto 1 |
| **(b+c) Recomendada** | `30 + VIT₁₀ × 5 / teto` | `mín(1000, 100 × n)` | Zero imortais por prova; raças iguais; a VIT ainda conta | A VIT ganha depois do nível 10 não muda a longevidade, só o HP |

`n` é o número do Level Up dentro da velhice (1, 2, 3…). Todas as divisões são inteiras.

**Cálculo (forma inteira da recomendação):**

```text
Nível_Velhice = 30 + (VIT_nível10 * 5) / teto_VIT     // 32 a 80, em qualquer raça
P_morte‰(n)   = mini(1000, 100 * n)                   // 10%, 20%, 30%... 100% no 10º
```

- **Prova da META-02:** com `n = 10`, `P_morte‰ = 1000`. Nenhum personagem passa do 10º Level Up
  de velhice. O teste unitário é uma linha.
- **Velhice esperada:** a chance de chegar vivo ao Level Up `n` é o produto
  `(1 − 0,1) × (1 − 0,2) × … `. A soma dessas chances dá 3,66 níveis, o que o lab confirma
  (3,63 a 3,70). É uma conta que cabe no quadro.
- **Profissões:** Soldados e Druidas com Maestria máxima chegam à velhice 12 a 19 níveis depois
  (marco 68 a 76, contra 56 a 57). A intenção da v0.1, de que essas profissões vivem mais, fica.

| Cenário (lab, parte 1) | v0.1: imortais | v0.1: cotas | (b+c): marco | (b+c): velhice | (b+c): cotas |
|---|---|---|---|---|---|
| Teto VIT 1 | 0% | 8,98 | 57,2 | 3,66 (máx 10) | 9,44 |
| Teto VIT 2 | 72,84% | 19,11 | 56,0 | 3,70 (máx 10) | 9,50 |
| Teto 1, VIT-chave M=1000 | 36,36% | 16,35 | 75,8 | 3,68 (máx 10) | 13,17 |
| Teto 2, VIT-chave M=1000 | 100% | 28,75 | 68,0 | 3,63 (máx 10) | 11,89 |

- **Variante:** passo 50 em vez de 100 (morte certa no 20º Level Up de velhice) dá velhice média
  de 5,3 níveis. Serve se o autor quiser uma velhice mais longa na META-01.
- **Muda no GDD:** R-FAM-04 e R-FAM-09 reescritas; a nota da `VIT` na Seção 4.1 e a observação de
  lore dos Silvanos deixam de valer.

---

## 3. D-02 — Escala de dano e HP (TTK)

**Problema.** Na v0.1, o dano nunca passa do `PoderBase`, mas o HP cresce com a VIT sem limite.
No lab, contando as esquivas, um ataque básico derruba o alvo em 14 ações no nível 1 e em 328 no
nível 100.

**Achado do lab:** consertar só o TTK expõe outro problema. O valor de um atributo depende da
fórmula. Na v0.1, a VEL rende em linha reta (mais VEL, mais ações), e os Fluvianos (VEL 3) vencem
67% a 74% dos duelos. Com o dano quadrático, a FOR passa a render ao quadrado, e os Terranos
(FOR 3) vencem 75%. "Soma 14 para todas as raças" não quer dizer raças equilibradas.

| Opção | Fórmula | TTK no nível 1 / 100 (ações, mín–máx entre pares de raças) | Vitória: maior diferença entre raças | Prós | Contras |
|---|---|---|---|---|---|
| v0.1 | `dano = PB × ATQ / (ATQ + RES)`, `HP = 20 + 10 × VIT` | 10–21 / 144–757 | 39 p.p. | — | Reprovada |
| (1) Dano quadrático | `PB × ATQ × ATQ / ((ATQ + RES) × D)`, D = 1, `HP = 10 + 10 × VIT` | 4–15 / 1–12 | 56 p.p. | Uma linha muda | Amplia o teto 3 da FOR: Terranos dominam |
| (2) `PoderBase` por nível | `PB = 10 + 5 × (nível − 1)` | 10–22 / 3–12 | 44 p.p. | Liga-se ao tier da arma (Seção 10, item 4) | Fluvianos dominam; teto VIT 2 aguenta o dobro |
| (3) HP normalizado | HP quase fixo | — (não simulada) | — | TTK constante | A VIT perde o sentido |
| **(4) Base por nível — recomendada** | `X_ef = 3 × nível + X` nos 8 atributos; PB como em (2); `HP = 10 + 2 × VIT_ef` | 6,6–8,5 / 5,0–7,3 | 20–41 p.p. | Cumpre a META-03 em todos os níveis e pares; o teto 3 rende ~30% a mais que o teto 1, não 3 vezes | Muda todas as fórmulas; o ganho de atributo pesa menos na tela |

**Cálculo (forma inteira da recomendação):**

```text
X_ef      = 3 * nível + X               // para FOR, ACE, PRE, INT, ESQ, VEL, RES e VIT
PB        = 10 + 5 * (nível - 1)        // MOCK; em produção vem do tier da arma ou da habilidade
Dano      = maxi(1, (PB * ATQ_ef) / (ATQ_ef + RES_ef))
HP_max    = 10 + 2 * VIT_ef
ATB       = A += VEL_ef                 // R-ATB-02 com a VEL efetiva
```

- **Por que funciona (conta de quadro):** com atributos iguais, o dano é `PB / 2 ≈ 2,5 × nível` e o
  HP é `≈ 2 × 4 × nível`. O nível se cancela: cerca de 3 golpes que acertam, ou 6 ações com
  metade de acertos. Daí as 5 a 8 ações em qualquer nível.
- **Por que a base 3:** um atributo de teto 3 cresce em média 1,5 por nível; um de teto 1, 0,5.
  Com a base, `(3 + 1,5) / (3 + 0,5) ≈ 1,29`. A raça pesa cerca de 30%, e o nível pesa mais.
  A base é um só número para ajustar.
- **O que continua aberto (META-05):** mesmo com a base, Silvanos perdem cerca de 72% dos duelos
  do nível 50 em diante, e Terranos vencem 68% a 69%. Isso vem do papel das raças (os Silvanos têm três tetos
  1 em FOR, RES e VIT) e se resolve nas habilidades de profissão (Seção 10, item 7), que ainda
  não existem. Recomendação: medir a META-05 de novo com o simulador real (A1) depois das
  habilidades, e não mexer nos tetos raciais agora.

---

## 4. D-04 — Regras finas do combate

**Problema.** Três detalhes do ATB e do acerto estão como proposta.

| Detalhe | Opções | Recomendação e porquê |
|---|---|---|
| Ação múltipla no mesmo tick (R-ATB-04) | (a) manter; (b) uma ação por tick | **(a) Manter.** Em `T` ticks, um combatente age `(T × VEL) / 1000` vezes, sem exceção. Com (b), quem passa de VEL 1000 perde ações, e a regra precisa de um "crédito" a mais. Com a D-02 recomendada, isso acontece a partir do nível ~220 (`VEL_ef ≈ 4,5 × nível`). |
| Acumulador de acerto (R-HIT-01) | (a) um por defensor; (b) um por par atacante–defensor | **(a) Um por defensor.** É um inteiro por combatente. Com (b), são até 9 numa luta 3 contra 3. A fração de acertos sobre o alvo continua a média dos `T` dos atacantes. |
| Exibir a cadência | (a) exibir; (b) esconder | **(a) Exibir.** O cliente roda o simulador determinístico, então a cadência já está no aparelho. Esconder é segurança por obscuridade. Exibida ("o próximo golpe neste alvo acerta"), vira decisão tática. |

---

## 5. D-05 — A Maestria evolui offline?

| Opção | Prós | Contras |
|---|---|---|
| (a) Só online | Simples; nada a auditar | O ofício some do jogo offline-first |
| (b) Offline, com o valor mudando no aparelho | Retorno imediato | O cliente calcularia um valor que o servidor precisa conferir, como uma luta |
| **(c) Offline como "treino pendente" — recomendada** | O mesmo padrão do Level Up pendente (R-LVL-01): o aparelho registra as ações no diário, e o servidor calcula a Maestria na sincronização | O jogador só vê a Maestria nova depois de sincronizar |

**Cálculo (retorno decrescente, em inteiros):**

```text
M = mini(1000, M + maxi(1, ((1000 - M) * 20) / 1000))     // por ação de ofício validada
```

- Do zero, chega a 500‰ em 36 ações, a 900‰ em 126, a 950‰ em 175 e a 1000‰ em 225.
- **Lição para a aula:** sem o `maxi(1, …)`, a conta para em 951‰ para sempre, porque
  `(1000 − 951) × 20 / 1000` dá 0 na divisão inteira. É a armadilha da Seção 8.0 em forma de
  exercício.
- **Alternativa mais simples:** `M = mini(1000, M + 5)`, linear, 200 ações até 1000‰.

---

## 6. D-06 — Distribuição `F_item` e itens inalcançáveis

**Problema.** O item cai se `(1000 − P_ind) ≤ Sorte`, ou seja, se `P_ind ≥ 1000 − Sorte`. Quem
decide a raridade é a distribuição de `P_ind`. E a Sorte típica é baixa: no lab, quem morre de
velhice termina com 480‰ a 630‰ em média, e um originário começa com 100‰.

| Opção | Prós | Contras |
|---|---|---|
| **(a) Intervalo uniforme `[P_min, P_max]` por item — recomendada** | Conta fechada; dois números por item; fácil de validar | Chance linear na Sorte, sem nuances |
| (b) Tabela discreta de valores com pesos | O designer desenha qualquer curva | Mais dados; a chance exige soma |
| (c) Piso de chance para todos | Ninguém fica sem item | Contraria a R-MON-04 |

**Cálculo (a):**

```text
limiar = 1000 - Sorte
se limiar > P_max:  chance = 0
se limiar <= P_min: chance = 1000‰
senão:              chance‰ = ((P_max - limiar + 1) * 1000) / (P_max - P_min + 1)
```

- **Exemplo:** item com `P_ind` em `[50, 350]`. Sorte 900‰: limiar 100, chance
  `(251 × 1000) / 301 = 833‰`. Sorte 700‰: limiar 300, chance `51 × 1000 / 301 = 169‰`.
  Sorte 600‰ ou menos: limiar ≥ 400, chance 0.
- **Dois botões para o designer:** a Sorte mínima que vê o item (`1000 − P_max`) e a chance com
  Sorte 900‰. Desses dois, saem `P_min` e `P_max`.
- **Itens inalcançáveis:** o carregador de configuração (`configloader`) recusa item com
  `P_max < 100` (nem a Sorte 900‰ o alcança) e avisa quando `P_max < 400` (só a Sorte 600‰ ou
  mais o vê, o que é raro, ver D-01 e META-04).

---

## 7. D-07 — Pistas da Sorte

| Opção | Prós | Contras |
|---|---|---|
| (a) Nenhuma (R-SOR-01 como está) | Mantém o mistério | A mecânica parece arbitrária |
| **(b) Três faixas visíveis — recomendada** | Retorno sem revelar o valor: comum (100‰–300‰), afortunado (400‰–600‰), abençoado (700‰–900‰), mostrado como aura quando a faixa muda | Revela a faixa; a R-SOR-01 passa a dizer "o valor exato nunca sai do servidor" |
| (c) Aviso a cada subida | Momento de suspense na tela de Level Up | Contando os avisos, o jogador descobre o valor exato (cada subida é +100‰) |

- **Ponto para a aula:** esconder o valor não protege nada (a nota de projeto do GDD já diz que
  as taxas se estimam com estatística). O sigilo da Sorte é de design, não de segurança.

---

## 8. D-08 — Regras sociais do casamento

> **Sem efeito desde a v0.5:** o casamento saiu do jogo com a família inteira (D-18, Seção 19).

| Ponto | Recomendação | Porquê |
|---|---|---|
| Monogamia | Um cônjuge vivo por vez | No banco, um índice único parcial (`WHERE ended_at IS NULL`) garante a regra |
| Divórcio | Permitido, com espera de 7 dias reais para novo casamento; os filhos não mudam | Evita trocar de cônjuge a cada cota |
| Viuvez | Novo casamento livre | A morte já é um custo |
| Pedido e aceite | Pedido online, com aceitar, recusar e bloquear (R-SOC-02); pedido expira em 7 dias | Exigência de loja (Seção 9) |
| Antiabuso | Os dois personagens no nível 10 ou mais e as duas contas com 7 dias ou mais; no máximo um casamento ativo entre o mesmo par de contas | Dificulta a conta secundária que só serve de "doadora" de genética |

- **Opções descartadas:** poligamia (mais cotas por personagem; desequilibra a META-07) e
  divórcio sem espera.

---

## 9. D-09 — Cota do nível 10 quando `VIT₁₀ = 1`

- **Com a D-01 recomendada, a pendência some:** o marco mínimo passa a 32, e todo personagem
  ganha as cotas dos níveis 10, 15, 20, 25 e 30.
- **Se o autor ficar com outra opção da D-01:** conceder a cota do nível 10 sempre (a regra vira
  "de 10 até o marco, inclusive o 10"). Afeta 0,15% a 0,20% dos personagens de teto VIT 1.

---

## 10. D-10 — Janela única por conta ou fusão de diários

| Opção | Prós | Contras |
|---|---|---|
| **(a) Janela única por conta (R-SYNC-03) — recomendada** | Uma linha ativa por conta no banco; nenhum conflito | Quem joga em dois aparelhos perde o diário não sincronizado do antigo, com aviso |
| (b) Janela por personagem | Dois aparelhos com personagens diferentes | Inventário da conta compartilhado: o mesmo item pode ser gasto nos dois |
| (c) Fusão de diários | Nada se perde | Resolver conflitos de estado (itens, XP, mortes) é um projeto à parte |

- **Ponto para a aula:** (c) é o problema clássico de réplicas que divergem. Vale como exercício,
  não como primeira versão.

---

## 11. D-11 — XP excedente depois da morte retroativa

| Opção | Prós | Contras |
|---|---|---|
| **(a) Perde-se (como está) — recomendada** | Nada a calcular | Pode frustrar; a tela de resolução precisa explicar |
| (b) Parte vai para os filhos vivos (por exemplo, 10%) | Reforça a família | Regra nova a auditar; incentivo a adiar a sincronização |
| (c) Vira moeda de "legado" da conta | Consolo | Depende da economia, que não existe ainda |

---

## 12. D-12 — Criação de personagens originários

> **v0.5:** sem família (D-18, Seção 19), a criação livre passou a ser a única origem de
> personagens. O problema abaixo, a herança perder valor, deixou de existir.

**Problema.** Se a criação for livre, casamento e herança perdem valor. Se for única, uma conta
cujos personagens morrem sem filhos fica travada.

| Opção | Prós | Contras |
|---|---|---|
| Livre enquanto houver vaga | Simples | A herança deixa de importar |
| Só na criação da conta | Herança vale muito | Conta travada se todos morrem |
| Um por semana | Ritmo controlado | Incentiva esperar |
| **3 na criação; outro só com menos de 3 vivos — recomendada** | Party completa no nível 10; a conta nunca trava; as outras 6 vagas só se enchem por herança | Quem perde personagens recebe originários de Sorte 100‰ |

- **Conta para a aula:** com 9 vagas e 3 originários, dois terços da conta dependem de
  casamento entre contas. A herança de Sorte dá ao filho, em média, 200‰ a 290‰ de partida contra
  100‰ do originário (lab, parte 2, dinastias).

---

## 13. D-13 — Público e classificação indicativa

> **v0.5:** os pedidos de casamento entre desconhecidos saíram (D-18, Seção 19). O mercado e os
> rankings continuam, e a leitura jurídica continua pendente.

**Problema.** O jogo tem mercado entre jogadores, pedidos de casamento entre desconhecidos e
rankings. Para menores, isso pede obrigações maiores (Seção 9). O estilo visual (cores vibrantes,
tom acessível) atrai público jovem.

| Opção | Prós | Contras |
|---|---|---|
| **(a) 18+ no lançamento — recomendada, com a ressalva abaixo** | Menos obrigações para um projeto pequeno | Mercado menor; o estilo visual pode atrair menores mesmo assim |
| (b) 12+ com recursos sociais limitados para menores | Público maior | Exige saber a idade do jogador e manter dois modos |
| (c) Livre | Público máximo | Mais obrigações; casamento e mercado ficam difíceis de justificar |

- **Ressalva:** esta análise não leu a Lei 15.211/2025 nem o guia da classificação indicativa.
  Antes de decidir, falta uma leitura com fontes conferidas (skill `pesquisar-com-fontes`),
  inclusive sobre se a lei vale para produtos que menores provavelmente acessam, qualquer que
  seja a classificação declarada.

---

## 14. D-14 — Licença de assets, nome e marca

| Opção | Prós | Contras |
|---|---|---|
| (a) Tudo reservado | Protege o produto | As aulas não podem reusar a arte |
| (b) Assets em CC BY-NC | Uso em aula livre | "Não comercial" é ambíguo, e a ADR 0007 pede licenças permissivas nas dependências |
| (c) Tudo aberto (CC BY) | Máxima didática | Qualquer um publica um clone nas lojas com a arte |
| **(d) Misto — recomendada** | Nome, marca e arte final reservados; um pacote de arte didática (placeholders) em CC BY 4.0, a mesma licença dos textos ([ADR 0010](../adr/0010-licencas-do-modelo-mit-e-cc-by.md)) | Dois pacotes de arte para manter |

- **Pede ADR**, porque muda a licença de uma pasta do repositório.

---

## 15. D-15 — Duração de sessão e curva de XP

**Ideia central para a aula:** o nível é o relógio da vida. A morte se testa por Level Up, então
a curva de XP decide quanto tempo real um personagem vive.

| Curva | XP para subir do nível `n` | Efeito |
|---|---|---|
| Exponencial | `100 × 2^n` | Os velhos quase não sobem de nível e, na prática, não morrem: a imortalidade volta pela porta dos fundos |
| Linear | `100 × n` | Cada nível demora mais que o anterior; a velhice dura meses |
| **Constante depois da maioridade — recomendada** | `100 × mini(n, 10)` | Depois do nível 10, cada nível custa o mesmo: a velhice e as gerações andam num ritmo previsível |

**Conta de exemplo (MOCK):** volta de 5 minutos com 5 lutas, 3 voltas por dia, 20 XP por vitória.
São 300 XP por dia. Depois do nível 10, cada nível custa 1.000 XP, ou 3,3 dias. Uma vida de 60
níveis (D-01) tem cerca de 50 níveis depois da maioridade: 167 dias, ou 5,5 meses por geração.
O autor ajusta um número (XP por nível) para escolher o ritmo das gerações.

- **Recomendação:** volta típica de 5 minutos (de 3 a 5 lutas e abrir o Baú) e uso diário de 15 a
  20 minutos. A META-06 vira "uma geração a cada 4 a 6 meses de jogo diário". O teto de XP por
  hora da R-SYNC-05 sai daqui: quem joga sem parar faz 100 XP a cada 5 minutos, 1.200 XP por
  hora; um teto do dobro disso, 2.400 XP por hora real, nunca pega quem joga honesto.

---

## 16. D-16 — Monetização

A R-SOC-04 já proíbe vender qualquer coisa aleatória.

| Opção | Prós | Contras |
|---|---|---|
| Pago (preço único) | Simples, sem compras no app | Poucos instalam um jogo pago |
| **Gratuito com cosméticos de compra direta e um pacote de apoiador — recomendada** | Não mexe no equilíbrio; bom exemplo de monetização ética para a aula | Receita incerta |
| Vender vagas de personagem | Receita | Mais vagas são mais cotas e mais Sorte herdada: paga para vencer |
| Anúncios com recompensa | Receita sem pagar | Rastreamento e consentimento (LGPD); pior com menores (D-13) |

---

## 17. Arquitetura — A1 a A5

As recomendações do [guia de arquitetura](ARQUITETURA.md), Seção 8, continuam de pé. Os prós e
contras:

| Dúvida | Recomendação | Prós | Contras |
|---|---|---|---|
| A1 — Simulador | Duas implementações (GDScript e Go) com vetores-ouro e testes diferenciais | Ensina determinismo; este lab é o primeiro passo | Duas bases de código para manter iguais |
| A2 — Banco e hospedagem | Cloud Run com PostgreSQL | Transações entre duas contas (casamento, mercado) com `SELECT … FOR UPDATE` | Custo fixo do banco gerenciado; SQLite não serve no Cloud Run |
| A3 — Quando gerar arte e som | Durante o desenvolvimento, com curadoria humana | Custo previsível; autoria humana | Sem retrato único por personagem no lançamento |
| A4 — SFX | Stable Audio Open Small, síntese procedural e bancos CC0; AudioGen vetado | Uso comercial permitido; síntese é didática | A licença da Stability tem teto de receita a acompanhar |
| A5 — Protocolo | REST com JSON (gzip) e OpenAPI; tokens assinados pelo servidor | Fácil de ler na aula e de testar | Mais bytes que um formato binário |

---

## 18. D-17 — Regras da fusão de diários

> Analisada na sessão [2026-12-11-04](../sessoes/2026-12-11-04-fusao-de-diarios.md), depois da
> decisão da D-10 (fusão de diários, R-SYNC-03).

**Problema.** Com uma janela offline por aparelho, dois aparelhos da mesma conta jogam em paralelo
a partir do mesmo estado. Na sincronização, o servidor precisa juntar os dois diários. Quatro
pontos estão abertos: a ordem dos lotes, o personagem jogado nos dois aparelhos, o item gasto
duas vezes e o Level Up resolvido por um lote enquanto o outro ainda usava os atributos antigos.

**A ideia que organiza as opções (boa para a aula):** separar o que **comuta** do que não comuta.

- **Comuta:** somar. XP, drops e treino de ofício se somam, e `a + b = b + a`. Não importa qual
  lote chega primeiro: o resultado final é o mesmo. Isso não precisa de regra de conflito.
- **Não comuta:** gastar um recurso que acaba (poção, item único) e morrer. Aqui a ordem muda o
  resultado. A saída clássica é **impedir o conflito antes**, reservando o recurso para um
  aparelho (custódia), em vez de resolvê-lo depois.

O GDD já tem as duas peças: a R-LVL-03 diz que uma luta vale com os atributos da época, e o
mercado já usa custódia (guia de arquitetura, 3.4).

### 18.1 Ordem dos lotes

| Opção | Prós | Contras |
|---|---|---|
| **(a) Ordem de chegada ao servidor — recomendada** | O servidor é a autoridade; uma fila, sem relógio do aparelho | Quem sincroniza primeiro "vence" no que não comuta |
| (b) Relógio do aparelho | Parece a ordem "real" | O relógio do aparelho não é confiável (R-SYNC-01) e pode ser adiantado de propósito |
| (c) Início da janela | Usa um tempo do servidor | Uma janela aberta antes, mas sincronizada depois, reescreveria o que já foi aceito |

### 18.2 Personagem jogado nos dois aparelhos (inclui o Level Up)

| Opção | Prós | Contras |
|---|---|---|
| **(a) Permitido: os ganhos se somam — recomendada** | Generaliza a R-LVL-03: cada lote é conferido contra o retrato do personagem na abertura da sua janela; o XP e os drops se somam; o servidor recalcula o nível pelo XP total e resolve cada Level Up uma vez só | Um personagem pode render em dobro com dois aparelhos (o teto da 18.4 limita) |
| (b) Reserva de personagem: cada personagem só joga num aparelho por vez | Nenhum conflito de personagem | Na prática, volta a "janela por personagem", que a D-10 recusou; trocar de aparelho pede estar online |
| (c) O último lote vence e o outro é descartado | Simples | Perde progresso, o contrário do que a D-10 quis |

**Exemplo (D-15: 1.000 XP por nível depois do Nível 10).** A personagem está no Nível 20 com 900
XP quando as duas janelas abrem. O aparelho A ganha 120 XP (6 vitórias) e o B ganha 80 XP
(4 vitórias), os dois com os atributos do Nível 20.

| Ordem | Depois do 1º lote | Depois do 2º lote |
|---|---|---|
| A, depois B | 1.020 XP: resolve o Level Up 21, sobram 20 | 100 XP no Nível 21 |
| B, depois A | 980 XP: nenhum Level Up | 1.100 XP: resolve o Level Up 21, sobram 100 |

Nos dois casos: Nível 21 com 100 XP, porque `900 + 120 + 80 = 1.100`. As 4 lutas do B valem com os
atributos do Nível 20, mesmo que o A tenha resolvido o Level Up antes (R-LVL-03).

**O caso que não comuta: a morte.** Se o Level Up resolvido no lote de A mata a personagem pela
velhice (R-FAM-09), as lutas dela no lote de B continuam válidas e os drops ficam, mas o XP dela
se perde (como na D-11). Os outros membros da party ganham normalmente.

### 18.3 Item gasto duas vezes

Exemplo: a conta tem 5 poções. Sem regra, A gasta 4 e B gasta 3: 7 poções de um estoque de 5.

| Opção | Prós | Contras |
|---|---|---|
| **(a) Custódia automática por janela — recomendada** | A janela que abre leva para o aparelho os itens livres da conta; a seguinte leva o que sobrou. Ninguém gasta o que não está no seu aparelho, e o conflito não existe. Quem joga num aparelho só não nota nada | O segundo aparelho pode abrir sem poções; os itens voltam ao servidor só na sincronização |
| (b) Custódia escolhida pelo jogador | Ele divide (3 poções para A, 2 para B) | Uma tela a mais ao abrir cada janela |
| (c) Saldo negativo vira dívida | Nada se recusa | A dívida pede regra de cobrança e vira brecha |
| (d) Recusar o lote que estoura o saldo | Simples | Perde o lote inteiro (R-SYNC-07), o contrário do que a D-10 quis |

- **Os drops** ganhos num aparelho ficam na custódia daquela janela até a sincronização.
- **Equipamento** vestido por um personagem não se gasta: os dois aparelhos o usam. Se a troca
  de equipamento offline for permitida, o estado final é o do último lote aceito.
- **Mercado:** o item anunciado já está em custódia do servidor e não entra em janela nenhuma.

### 18.4 Limites contra a multiplicação de aparelhos

| Opção | Prós | Contras |
|---|---|---|
| **(a) Até 2 janelas ativas por conta; teto de XP por hora real da conta inteira — recomendada** | Celular e tablet funcionam; uma fazenda de aparelhos não multiplica o ganho: o teto da R-SYNC-05 (2.400 XP por hora real) vale para a soma dos aparelhos | Quem joga em dois aparelhos ao mesmo tempo, sem parar, bate no teto |
| (b) Janelas ilimitadas, teto por aparelho | Liberdade total | Dez aparelhos rendem dez vezes |
| (c) Até 3 janelas ativas | Cobre celular, tablet e outro aparelho | Mais custódia fragmentada |

### Recomendação em uma frase

Os lotes entram **em ordem de chegada**; o que **soma** se funde sem regra (XP, drops, treino);
o que **se gasta** fica em **custódia da janela**; um personagem pode jogar nos dois aparelhos,
e cada luta vale com os atributos da sua janela; **até 2 janelas** ativas e o teto de XP é **da
conta**. Com isso, um lote só é recusado por fraude (R-SYNC-07), nunca por conflito.

**Decisão do autor:** as quatro recomendações, sem mudança (respostas no log da sessão
2026-12-11-04). Entraram no GDD v0.4 como R-SYNC-03, R-SYNC-05 e R-SYNC-08 a R-SYNC-10, e no guia
de arquitetura v0.4 (fluxo de sincronização e modelo de dados).

---

## 19. D-18 — Retirada do casamento e do sistema de família

> Decidida na sessão [2026-12-13-01](../sessoes/2026-12-13-01-sem-casamento.md), a pedido do autor:
> "vamos tirar a parte de casamento do jogo, pode trazer alguns problemas".

**Problema.** O casamento entre contas (R-FAM-01 e R-FAM-02) era o único jeito de gerar filhos.
Dele dependiam as cotas de filho (R-FAM-05 a R-FAM-08), a genética mista e a herança de Sorte
(R-GEN-01 a R-GEN-07), a META-07 e a anonimização da genealogia (R-SOC-03). Tirar o casamento
obriga a dizer o que acontece com o resto.

| Opção | Prós | Contras |
|---|---|---|
| (a) Herança dentro da própria conta — era a recomendada | Sai todo o contato entre jogadores (pedido, aceite, divórcio, antiabuso, R-SOC-02); ficam a genética mista, a Sorte herdada e as metas, com os números do lab quase iguais | Continua havendo pares que geram filhos; a guarda (R-FAM-07) deixa de existir |
| (b) Herdeiro de um só personagem | Sem pares e sem sexo na regra | Sai a genética mista; a herança de Sorte pede fórmula nova e o lab precisa medir de novo |
| **(c) Tirar a família inteira — escolhida pelo autor** | A regra mais curta; nenhum contato entre jogadores fora do mercado; menos código (sem o pacote `genetics/` e sem as tabelas `lineage` e `marriages`) | O jogo perde as dinastias; todo personagem é originário |

### Cálculo: o que muda na Sorte

Sem herança, todo personagem começa em 100‰ e vive como a primeira geração das dinastias do lab
(tabela `1/2^d`, pareamento aleatório, em
[`simulacao/decisoes_resultados.txt`](simulacao/decisoes_resultados.txt)):

| | Sorte inicial média | Sorte final média | Chega a 900‰ |
|---|---|---|---|
| Com herança (gerações 2 a 6) | 243‰ a 253‰ | 575‰ a 581‰ | 0% a 0,15% |
| **Sem herança (geração 1)** | **100‰** | **565‰** | **0,10%** |

A programação dinâmica dá 0,07% em 60 Level Ups a partir de 100‰ (GDD, Seção 8.4). A META-04
(cerca de 0,1%) continua cumprida, e a perda média de Sorte é pequena, porque a herança dividia
por 4 a soma dos pais.

### O que fica e o que sai

- **Fica:** maioridade no Nível 10 (R-FAM-03), marco da velhice (R-FAM-04), morte por velhice
  (R-FAM-09) e efeitos da morte (R-FAM-10), com os mesmos IDs; a META-01 e a META-02; a criação
  livre de originários (R-ACC-02, D-12), agora a única origem de personagens.
- **Sai:** R-FAM-01, R-FAM-02, R-FAM-05 a R-FAM-08, R-GEN-01 a R-GEN-07 e a META-07. Os IDs não se
  reusam. A D-08 perde o efeito.
- **Muda:** a META-06 passa a medir uma vida (4 a 6 meses), não uma geração; a R-SOC-02 vale só
  para o mercado; a R-SOC-03 só remove os personagens da conta excluída.
- **Não muda:** as ADRs 0018 e 0021 citam o casamento no contexto, mas as decisões delas
  continuam de pé pelo mercado (transação entre duas contas) e pelas chamadas online do Baú.
  ADR aceita não se edita; o porquê fica registrado aqui e no log da sessão.
- **O laboratório** [`decisoes_lab.py`](simulacao/decisoes_lab.py) continua medindo cotas e
  dinastias: é o registro da análise da v0.3, e os números da geração 1 servem à v0.5.

**Decisão do autor:** opção (c), "Tirar a família inteira". Entrou no GDD v0.5 e no guia de
arquitetura v0.5.
