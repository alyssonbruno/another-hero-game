# ADR 0021: Comunicação por gRPC com protobuf

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-03](../sessoes/2026-12-11-03-pendencias-do-gdd.md)
- **Quem decidiu:** a pessoa responsável (respostas "Usar o protobuf como protocolo de comunicação" e
  "gRPC", itens 18 e 21 de o log da sessão 2026-12-11-03, em "Decisões e porquês")

## Contexto

O cliente e o servidor trocam lotes de sincronização (diário offline, resultados de lutas,
tokens de janela) e chamadas online (casamento, mercado, Baú). O guia de arquitetura v0.2
recomendava REST com JSON e contrato OpenAPI (dúvida A5). A pessoa responsável escolheu
protobuf, com gRPC como transporte.

## Opções consideradas

- **REST com JSON e OpenAPI.** Fácil de ler e de testar à mão; mais bytes; o contrato é um
  documento à parte do código.
- **Protobuf sobre HTTPS, sem gRPC.** Contrato em `.proto`, mensagens binárias, transporte HTTP
  simples.
- **gRPC com protobuf.** Contrato em `.proto` com os serviços e os métodos, código gerado para o
  servidor e geração de tipos; exige HTTP/2 no cliente.

## Decisão

Cliente e servidor se comunicam por gRPC, com as mensagens e os serviços definidos em arquivos
protobuf.

- O contrato fica em `server/api/proto/`, versionado no nome do pacote protobuf (por exemplo,
  `jogo.v1`). `client_version` e `sim_version` continuam em cada lote.
- Continua valendo do guia de arquitetura: só têm valor de segurança os tokens assinados pelo
  servidor; o cliente não guarda chave secreta.

## Consequências

- O guia de arquitetura troca REST, JSON e OpenAPI por gRPC e protobuf no fluxo e na A5.
- **A conferir antes de implementar:** o Godot não traz cliente gRPC de fábrica. A sessão que
  começar o cliente de rede precisa escolher um plugin ou uma ponte, conferir a licença dele pela
  ADR 0007 e confirmar o suporte a HTTP/2 em Android e iOS. Se não houver caminho viável, a
  decisão volta à pessoa responsável, com o protobuf sobre HTTPS como alternativa.
- O diário offline pode usar as mesmas mensagens protobuf; o esquema JSON do diário previsto na
  v0.2 sai.
- Para a aula, o contrato tipado em `.proto` substitui a leitura do JSON à mão; depurar pede
  ferramentas que leiam o binário.

## Referências

- [Guia de arquitetura](../design/ARQUITETURA.md), Seção 8, A5.
- [ADR 0007](0007-so-dependencias-de-licenca-permissiva.md) e
  [ADR 0014](0014-servidor-em-go-e-cliente-em-godot.md).
