# Sessão 2026-12-11-04: D-17: regras da fusão de diários

- **Data:** 2026-12-11
- **Situação:** encerrada
- **Ramo:** `claude/zen-hamilton-ezyxij`
- **Commit base:** `a235d22c738a`
- **Log anterior:** [2026-12-11-03 (pendencias-do-gdd)](2026-12-11-03-pendencias-do-gdd.md)
- **Participantes:** a pessoa responsável e um agente de IA (Claude Opus 5.5, no Claude Code em sessão na nuvem); o rodapé dos commits identifica a ferramenta

Os commits desta sessão levam o rodapé `Sessao: 2026-12-11-04`.

## Pedidos

1. > Abra uma nova sessão para decidir a D-17

## Objetivo

Decidir a D-17 do GDD v0.3, as regras da fusão de diários offline de mais de um aparelho
(R-SYNC-03), com opções, prós e contras e um exemplo numérico, e levar a decisão ao GDD e ao guia
de arquitetura.

## Contexto herdado

- O PR #4 (sessão 2026-12-11-03) foi mesclado. O ramo da sessão foi refeito a partir de
  `origin/main` em `a235d22`, como manda a regra para ramo de PR já mesclado.
- A sessão 2026-12-11-03 decidiu a D-10 como fusão de diários e criou a D-17 com quatro pontos:
  ordem dos lotes, personagem jogado em dois aparelhos, item gasto duas vezes e Level Up resolvido
  por um lote enquanto o outro usava os atributos antigos. Até a D-17, o servidor recusa o lote
  que conflita.
- Outras perguntas "(perguntar)" do painel: o lore dos Silvanos (feita nesta sessão); a D-13 e a
  CC BY-NC com marca dependem de leitura com fontes, ainda não feita.

## O que foi feito

- [`PENDENCIAS.md`](../design/PENDENCIAS.md), Seção 18: análise da D-17 com opções, prós e
  contras, o critério "o que comuta e o que não comuta" e exemplos numéricos (XP em duas ordens,
  poções gastas duas vezes, morte num lote).
- [GDD v0.4](../design/GDD.md): R-SYNC-03 reescrita (até 2 janelas), R-SYNC-05 com teto da conta,
  novas R-SYNC-08 (ordem de chegada), R-SYNC-09 (personagem em dois aparelhos) e R-SYNC-10
  (custódia por janela); R-MON-02 cita a custódia; observação de lore decidida; D-17 marcada como
  decidida na Seção 11.
- [Guia de arquitetura v0.4](../design/ARQUITETURA.md): fluxo de sincronização com fila por conta,
  fusão e custódia; tabelas `window_snapshots` e `window_custody` no esboço do modelo de dados.

## Em andamento

Nada.

## Decisões e porquês

**Decisões da pessoa responsável**

A análise com as opções, os prós e contras e os exemplos está em
[`PENDENCIAS.md`](../design/PENDENCIAS.md), Seção 18.

1. D-17, ordem dos lotes: opções "Chegada ao servidor" (recomendada), "Relógio do aparelho" e
   "Início da janela". Resposta: "Chegada ao servidor".
2. D-17, personagem nos dois aparelhos: opções "Permitir e somar" (recomendada), "Reservar
   personagem" e "Último lote vence". Resposta: "Permitir e somar".
3. D-17, item gasto duas vezes: opções "Custódia automática" (recomendada), "Custódia escolhida",
   "Saldo vira dívida" e "Recusar o lote". Resposta: "Custódia automática".
4. D-17, limites: opções "2 janelas, teto da conta" (recomendada), "3 janelas, teto da conta" e
   "Ilimitadas, teto por aparelho". Resposta: "2 janelas, teto da conta".
5. Lore (pendência "(perguntar)" do painel): pergunta "O lore pede Silvanos longevos?", com as
   opções "Não, raças iguais" (recomendada), "Sim, com bônus pequeno" e "Decidir depois".
   Resposta: "Não, raças iguais".

**Escolhas do agente**

- Organizar a análise pelo que comuta (soma) e pelo que não comuta (gasto, morte) (escolha do
  agente): é o critério que decide onde precisa de regra e rende uma aula sobre réplicas.
- A D-17 fica no GDD, sem ADR (escolha do agente): como a D-10 na sessão anterior, é regra de
  jogo e de sincronização, não estrutura do repositório.

## Verificação

**Verificado**

- `uv run ruff check .`: "All checks passed!"; `uv run ruff format --check .`: 130 arquivos já
  formatados.
- `uv run pytest`: 2634 passaram e 3 foram pulados (grupo opcional `tabelas`).
- `uv run python tools/verificar.py --base origin/main`: 18 verificações, 0 reprovações, 0 avisos.
- O exemplo da R-SYNC-09 foi conferido à mão nas duas ordens: 900 + 120 + 80 = 1.100, Nível 21 com
  100 XP.

**Não verificado**

- Nenhum código implementa a fusão ainda: as regras foram conferidas só por leitura e pelo
  exemplo.
- A integração contínua do PR desta sessão, que roda depois do envio.

## Problemas e lições

- **Ramo já mesclado.** O ramo `claude/zen-hamilton-ezyxij` tinha sido mesclado pelo PR #4. Foi
  refeito a partir de `origin/main`; como `origin/main` já continha o ramo remoto, o envio foi um
  avanço simples, sem força.
- **Para a próxima sessão:** a custódia por janela pressupõe que o inventário seja da conta e que
  existam itens livres e itens vestidos. A economia e os itens (GDD, Seção 10, itens 3 e 4) ainda
  não estão especificados; quando estiverem, conferir se a R-SYNC-10 cobre todos os tipos.

## Pendências

- [ ] (responsável) Revisar e mesclar o PR desta sessão.
- [ ] (agente) Ler a Lei 15.211/2025 e o guia da classificação indicativa com fontes conferidas e
  levar a decisão final da D-13 (perguntar).
- [ ] (agente) Conferir se a CC BY-NC 4.0 cobre direitos de marca (ADR 0022) (perguntar).
- [ ] (agente) Antes do cliente de rede, conferir um cliente gRPC para o Godot (ADR 0021).
- [ ] (agente) Conferir os serviços da Magalu Cloud (ADR 0018).
- [ ] (responsável) Especificar as habilidades de profissão e medir de novo a META-05.
- [ ] (responsável) Ligar a proteção do ramo principal no servidor.

## Como desfazer

A sessão entra no ramo principal por um commit de merge. Para desfazê-la, numa sessão nova:

```bash
git revert -m 1 <commit de merge desta sessão>
```

Isso cria um commit de reversão. Nada do histórico é apagado.

Operação externa: a abertura do PR desta sessão, em rascunho. Para desfazer, a pessoa responsável
fecha o PR sem mesclar.
