# ADR 0018: Hospedagem portável entre AWS e Magalu Cloud

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-03](../sessoes/2026-12-11-03-pendencias-do-gdd.md)
- **Quem decidiu:** a pessoa responsável (respostas "O padrão de hospedagem é AWS ou Magalu Cloud" e
  "Portável nas duas", itens 18 e 20 de o log da sessão 2026-12-11-03, em "Decisões e porquês")

## Contexto

O servidor precisa de hospedagem e de um banco com transações entre duas contas (casamento e
mercado com custódia). O guia de arquitetura v0.2 recomendava Cloud Run com PostgreSQL, no GCP
(dúvida A2). A pessoa responsável definiu que o padrão de hospedagem é AWS ou Magalu Cloud.

## Opções consideradas

- **Cloud Run com PostgreSQL (GCP).** A recomendação anterior; fora do padrão da pessoa
  responsável.
- **Só AWS.** Um provedor, com os serviços gerenciados dele; o código pode passar a depender de
  serviços que só ele tem.
- **Só Magalu Cloud.** Provedor nacional; o catálogo de serviços gerenciados precisa ser
  conferido.
- **Portável entre AWS e Magalu Cloud.** O servidor e o banco usam só o que os dois oferecem; a
  escolha do provedor fica para o deploy.

## Decisão

A hospedagem é portável entre AWS e Magalu Cloud: o servidor Go roda em contêiner, o banco é
PostgreSQL, e o código não usa serviço exclusivo de um provedor.

- O que muda entre os provedores (endereço do banco, segredos, armazenamento de arquivos) entra
  por configuração e variáveis de ambiente, nunca no código.
- O ambiente local continua o `compose.yaml` com o PostgreSQL da linha fixada pela ADR 0016.
- Armazenamento de arquivos, se preciso, usa a interface compatível com S3, que os dois provedores
  precisam oferecer (a conferir na Magalu Cloud antes de usar).

## Consequências

- A etapa de publicação do fluxo `deploy.yml` (ADR 0015) pode ser escrita para um provedor de
  cada vez, sem mudar o servidor.
- Abre-se mão de facilidades exclusivas de um provedor (filas, funções, bancos próprios).
- O guia de arquitetura troca o GCP por AWS ou Magalu Cloud na infraestrutura do servidor. A
  geração de áudio continua no GCP (ADR 0020), fora do servidor do jogo.
- Falta conferir, numa sessão com fontes, os serviços de contêiner e de PostgreSQL gerenciado
  da Magalu Cloud.

## Referências

- [Guia de arquitetura](../design/ARQUITETURA.md), Seção 8, A2.
- [ADR 0014](0014-servidor-em-go-e-cliente-em-godot.md),
  [ADR 0015](0015-verificacoes-leves-no-pr-e-pesadas-no-deploy.md) e
  [ADR 0016](0016-versoes-fixadas-e-sem-subida-automatica-de-versao-maior.md).
