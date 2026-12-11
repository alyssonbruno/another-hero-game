# ADR 0020: Áudio gerado no GCP

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-03](../sessoes/2026-12-11-03-pendencias-do-gdd.md)
- **Quem decidiu:** a pessoa responsável (respostas "os áudios serão gerados no GCP" e "Todo áudio no
  GCP", itens 18 e 22 de o log da sessão 2026-12-11-03, em "Decisões e porquês")

## Contexto

O jogo precisa de música, voz e efeitos sonoros (SFX). O guia de arquitetura já previa música
com Lyria e voz com o Cloud Text-to-Speech, ambos do GCP. Para os SFX (dúvida A4), recomendava
Stable Audio Open Small, síntese procedural e bancos CC0, e vetava o AudioGen (pesos sem uso
comercial). A hospedagem do servidor saiu do GCP (ADR 0018), mas a pessoa responsável quer a
geração de áudio no GCP.

## Opções consideradas

- **Todo áudio no GCP.** Música (Lyria) e voz (Cloud TTS) pelos serviços do Google; SFX com o
  Stable Audio Open Small rodando numa máquina do GCP, mais síntese procedural e CC0. Um só
  provedor para o pipeline de áudio.
- **Só serviços do Google, sem Stable Audio.** Menos peças; os SFX dependeriam de modelos que não
  são feitos para efeitos curtos.
- **SFX fora do GCP.** Mais um provedor no pipeline, sem ganho.

## Decisão

Todo o áudio do jogo é gerado no GCP: música com o Lyria, voz com o Cloud Text-to-Speech e SFX
com o Stable Audio Open Small numa máquina do GCP, completados por síntese procedural e bancos
CC0. O AudioGen segue vetado.

## Consequências

- O pipeline de áudio é de desenvolvimento (ADR 0019): roda fora do servidor do jogo, e a conta
  do GCP não entra no deploy.
- A licença do Stable Audio Open Small tem teto de receita anual para uso comercial (guia de
  arquitetura, A4): é preciso acompanhá-la.
- Os bancos CC0 e o que se gerar entram no `LICENSES.md` previsto pelo guia de arquitetura, com
  o modelo e a versão de cada arquivo.

## Referências

- [Guia de arquitetura](../design/ARQUITETURA.md), Seções 5 e 8 (A4), e as fontes listadas lá.
