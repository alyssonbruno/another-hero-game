# Sessão 2026-12-13-01: Retirada do casamento e da família

- **Data:** 2026-12-13
- **Situação:** encerrada
- **Ramo:** `claude/confident-knuth-snqcbf`
- **Commit base:** `99a0e3670887`
- **Log anterior:** [2026-12-11-04 (fusao-de-diarios)](2026-12-11-04-fusao-de-diarios.md)
- **Participantes:** a pessoa responsável (autora do jogo) e o agente de IA Claude Code (Claude Opus 5.5)

Os commits desta sessão levam o rodapé `Sessao: 2026-12-13-01`.

## Pedidos

1. > Pensando melhor, vamos tirar a parte de casamento do jogo, pode trazer alguns problemas.

## Objetivo

Tirar do design o casamento e, por decisão da pessoa responsável, todo o sistema de família (filhos, cotas, genética mista e herança de Sorte), deixando a velhice e a morte natural, no GDD v0.5 e nos documentos que dependem dele.

## Contexto herdado

- O painel pedia revisar e mesclar o PR da sessão 2026-12-11-04: já foi mesclado (PR #5).
- As pendências "(perguntar)" do painel (leitura da Lei 15.211/2025 para a D-13 e a CC BY-NC 4.0 e marca) não foram feitas nesta sessão: o pedido é outro. Ficam no painel.
- O ramo principal chegou com a verificação `requisitos` reprovada: o PR #3 do bot de atualização subiu `lark` (1.2.2 → 1.3.1) e `mando` (0.7.1 → 0.8.2) só no `requirements-dev.txt`, sem o `uv.lock`. Ver "Problemas e lições".

## O que foi feito

- Conserto do ramo principal: o `requirements-dev.txt` volta `lark` (1.2.2) e `mando` (0.7.1) às versões do `uv.lock` (commit `9daafe5`).
- [GDD](../design/GDD.md) v0.5 sem casamento e sem família (D-18): saem R-FAM-01, R-FAM-02, R-FAM-05 a R-FAM-08, R-GEN-01 a R-GEN-07 e a META-07; a Seção 3 vira "Personagens, conta e ciclo de vida", com a 3.2 "Maioridade, velhice e morte natural"; ajustadas R-ACC-02, R-CHR-01, R-DET-03, R-SOR-03, R-SOC-01 a R-SOC-04, META-04, META-06, Seção 8.4, Seção 8.8 e a tabela de decisões (D-08, D-12 e a nova D-18).
- [Guia de arquitetura](../design/ARQUITETURA.md) v0.5: sai o pacote `genetics/`, as tabelas `lineage` e `marriages`, a anonimização da genealogia e o casamento das transações entre contas; `race_lineage` vira `race`.
- [`PENDENCIAS.md`](../design/PENDENCIAS.md): nova Seção 19 (D-18), com as opções, o cálculo da Sorte sem herança e o que fica, sai e muda; avisos nas Seções 8 (D-08), 12 (D-12) e 13 (D-13).

## Em andamento

Nada.

## Decisões e porquês

**Da pessoa responsável**

- **O que acontece com a família sem o casamento (D-18).** Opções oferecidas: (a) herança dentro da própria conta (recomendada), (b) herdeiro de um só personagem, (c) tirar a família inteira. Resposta: "Tirar a família inteira". Ela escolheu outra opção que não a recomendada.

**Do agente**

- Os IDs das regras retiradas não se reusam, e as que ficaram mantêm o prefixo `R-FAM` (escolha do agente): testes e código citam os IDs, e trocar o prefixo quebraria a rastreabilidade.
- A META-06 passou a medir "uma vida", não "uma geração", com o mesmo valor (escolha do agente): sem filhos não há geração, e a meta já media o tempo de vida de um personagem pela curva de XP.
- A R-SOC-02 ficou só com a parte do mercado, e a R-SOC-03 só com a remoção dos personagens (escolha do agente): o resto delas dependia do casamento ou da genealogia.
- O `decisoes_lab.py` não mudou (escolha do agente): é o registro da análise da v0.3, e os números da geração 1 servem à v0.5.
- As ADRs 0018 e 0021 não ganharam substituta (escolha do agente): só citam o casamento no contexto, e as decisões delas continuam de pé pelo mercado e pelo Baú. O porquê está no `PENDENCIAS.md`, Seção 19.
- Nas dependências, voltar ao `uv.lock` em vez de subir o lock (escolha do agente): as versões do bot não cabem nas dependências do `gdtoolkit`.

## Verificação

**Verificado**

- `uv run python tools/verificar.py`: 15 verificações, 0 reprovações (3 puladas, que pedem `--base`).
- `uv run pytest`: 2634 passaram, 3 pulados (grupo opcional `tabelas`).
- `uv run ruff check .` e `uv run ruff format --check .`: sem achados (131 arquivos).
- `uv run python docs/design/simulacao/decisoes_lab.py`: a saída é igual ao `decisoes_resultados.txt`; deu 0,0697% de Sorte 900‰ em 60 Level Ups a partir de 100‰ e, nas dinastias (tabela `1/2^d`), a geração 1 com fim médio de 565‰ e 0,10% em 900‰, os números citados na v0.5.
- `uv lock` recusa `lark==1.3.1` (o `gdtoolkit` 4.5 fixa `lark[regex]==1.2.2`) e `mando==0.8.2` (o `radon` 6.0.1 exige `mando<0.8`).
- Busca por "casament", "cônjuge", "genétic", "R-GEN", "herança" e "dinast" em `docs/design/GDD.md` e `ARQUITETURA.md`: só sobram as notas de retirada.

**Não verificado**

- Os blocos de Go e GDScript não mudaram e não rodaram nesta sessão (nada de código de jogo foi alterado).
- Não se conferiu se o bot de atualização vai propor de novo as mesmas subidas impossíveis.

## Problemas e lições

- O ramo principal chegou com a verificação `requisitos` reprovada, e o commit de abertura da sessão falhou por isso. O PR #3 do bot subiu `lark` e `mando` só no `requirements-dev.txt`; as duas versões são incompatíveis com o `gdtoolkit`. Contorno: abri a sessão com `--sem-commit`, voltei o arquivo às versões do `uv.lock` num commit próprio e fiz o commit de abertura em seguida. Lição: o PR do bot que muda só um `requirements*.txt` precisa da verificação `requisitos` antes do merge.

## Pendências

- [ ] (responsável) Revisar e mesclar o PR #6 desta sessão.
- [ ] (responsável) Decidir se o bot de atualização deve ignorar `lark` e `mando` enquanto o `gdtoolkit` os fixar (perguntar). Opções: (a) acrescentar um `ignore` no `.github/dependabot.yml` para as duas (recomendada: o bot deixa de abrir PR impossível); (b) deixar como está e fechar à mão os PRs que vierem.

## Como desfazer

A sessão entra no ramo principal por um commit de merge. Para desfazê-la, numa sessão nova:

```bash
git revert -m 1 <commit de merge desta sessão>
```

Isso cria um commit de reversão. Nada do histórico é apagado.

Nenhuma operação externa além do envio do ramo e do PR #6 em rascunho.
