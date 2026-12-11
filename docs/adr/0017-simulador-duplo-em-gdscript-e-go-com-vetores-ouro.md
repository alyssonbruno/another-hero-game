# ADR 0017: Simulador duplo em GDScript e Go com vetores-ouro

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-03](../sessoes/2026-12-11-03-pendencias-do-gdd.md)
- **Quem decidiu:** a pessoa responsável, que aceitou a recomendação A1 do guia de arquitetura
  (resposta "Todo áudio no GCP", item 22 de o log da sessão 2026-12-11-03, em "Decisões e porquês", que fecha A1 e A3 como recomendadas)

## Contexto

O combate é determinístico (GDD, R-DET-01): o cliente simula as lutas offline e o servidor as
re-simula para auditar. As duas simulações precisam dar o mesmo resultado, bit a bit, em
linguagens diferentes: GDScript no cliente e Go no servidor (ADR 0014). O guia de arquitetura
deixou aberta a dúvida A1: como compartilhar o simulador.

## Opções consideradas

- **(A) Duas implementações, conferidas por vetores-ouro e testes diferenciais.** Cada
  linguagem tem o seu simulador; arquivos JSON com entradas e eventos esperados, cada um ligado a
  uma regra `R-*`, e lutas geradas em massa comparam as duas. Ensina determinismo e testes; custa
  manter duas bases de código iguais.
- **(B) Go embutido no Godot por GDExtension.** Uma implementação só, mas com compilação cruzada
  para Android e iOS, pesada para o curso.
- **(C) Godot sem tela no servidor, só para auditar.** Fonte única de verdade, mas mais lenta e
  com um processo a mais no deploy.
- **Não decidir.** O servidor não tem como auditar as lutas.

## Decisão

O simulador de combate tem duas implementações, uma em GDScript (cliente) e outra em Go
(servidor), e a igualdade entre elas é conferida por vetores-ouro e testes diferenciais.

- Os vetores-ouro ficam em `shared-sim/golden/`, um JSON por caso, cada um citando a regra `R-*`
  que exercita e a `sim_version`. A especificação em pseudocódigo fica em `shared-sim/SPEC.md`.
- Os testes diferenciais geram lutas com semente fixa e comparam as saídas das duas
  implementações na integração contínua.
- A opção (C) fica como plano B, se a paridade virar problema.

## Consequências

- Toda mudança de regra de combate muda as duas implementações e os vetores no mesmo PR.
- A pasta `shared-sim/` passa a existir e entra no mapa do `AGENTS.md` quando for criada.
- Os testes diferenciais precisam do Godot sem tela; pela ADR 0015, rodam no fluxo pesado.
- As regras de determinismo do guia de arquitetura (inteiros, sem `map` do Go na simulação)
  passam a ser obrigatórias nas duas linguagens.

## Referências

- [Guia de arquitetura](../design/ARQUITETURA.md), Seção 8, A1.
- [ADR 0014](0014-servidor-em-go-e-cliente-em-godot.md) e
  [ADR 0015](0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md).
