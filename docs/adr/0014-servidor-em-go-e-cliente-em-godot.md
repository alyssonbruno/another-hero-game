# ADR 0014: Servidor em Go e cliente em Godot

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-01](../sessoes/2026-12-11-01-fundacao-do-jogo.md)
- **Quem decidiu:** a pessoa responsável escolheu a pilha no guia de arquitetura que escreveu
  (versão 0.1, anexada ao pedido 1 da sessão) e pediu no pedido 3 que o repositório fosse
  ajustado "para as linguagens Go e Godot". A organização das pastas é proposta do agente, que a
  pessoa responsável aceitou na sessão; a resposta está no log

## Contexto

O repositório nasceu do modelo de trabalho com agentes, que só tem ferramentas de processo em
Python. Ele passa a guardar um jogo: um RPG em turnos para Android e iOS, com um servidor
autoritativo que re-simula as lutas offline e guarda os atributos secretos. O guia de
arquitetura ([`docs/design/ARQUITETURA.md`](../design/ARQUITETURA.md)) já definia as duas
linguagens e as pastas `/client` e `/server`. Faltava levar isso ao repositório, para que as
verificações, as ferramentas e a próxima sessão saibam onde mora cada parte.

## Opções consideradas

- **Não fazer nada agora** e esperar o primeiro código. As verificações e a atualização
  automática de dependências continuariam cegas para Go e Godot, e a primeira sessão de código
  teria de decidir a estrutura no meio do trabalho.
- **Cliente em Godot com C#** em vez de GDScript. O guia escolheu GDScript, que vem com o motor e
  não pede outro ambiente de compilação para os alunos.
- **Outro motor ou outra linguagem de servidor.** Contraria a escolha do guia, sem pedido.
- **Go em `server/` e Godot com GDScript em `client/`.** Segue o guia. Escolhida.

## Decisão

O servidor é escrito em Go e mora em `server/`, como um módulo Go próprio (`server/go.mod`). O
cliente é um projeto Godot em GDScript e mora em `client/` (`client/project.godot`). Os documentos
de design do jogo moram em `docs/design/`. As ferramentas de processo em Python continuam em
`tools/`, sem mudar de papel.

Onde moram as versões de cada ferramenta está na
[ADR 0016](0016-versoes-fixadas-e-sem-subida-automatica-de-versao-maior.md). Quais verificações
rodam no PR e quais rodam no deploy está na
[ADR 0015](0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md).

Esta ADR não decide as dúvidas abertas do guia de arquitetura (como compartilhar o simulador de
combate, o banco e a hospedagem, o protocolo, os pipelines de arte e de som). Cada uma, quando
decidida, vira uma ADR própria.

## Consequências

- Quem trabalha no repositório precisa de três ambientes: o uv (processo), o Go (servidor) e o
  Godot (cliente). As verificações de formatação do GDScript usam um pacote Python, instalado
  pelo uv junto com as outras dependências de desenvolvimento.
- A exportação para iOS exige macOS com Xcode. A integração contínua não gera os pacotes das
  lojas.
- O `AGENTS.md`, o `README.md` e o mapa de pastas passam a citar `server/`, `client/` e
  `docs/design/`.
- O módulo Go tem um caminho de importação ligado ao endereço do repositório. Se o repositório
  mudar de nome ou de dono, o `go.mod` e as importações mudam junto.

## Referências

- [`docs/design/ARQUITETURA.md`](../design/ARQUITETURA.md) e
  [`docs/design/GDD.md`](../design/GDD.md): o guia de arquitetura e o documento de design.
- Log da sessão [2026-12-11-01](../sessoes/2026-12-11-01-fundacao-do-jogo.md), pedidos 1 e 3.
- [ADR 0015](0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md) e
  [ADR 0016](0016-versoes-fixadas-e-sem-subida-automatica-de-versao-maior.md).
