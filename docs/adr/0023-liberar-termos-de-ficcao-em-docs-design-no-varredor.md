# ADR 0023: Liberar termos de ficção em docs/design no varredor

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-03](../sessoes/2026-12-11-03-pendencias-do-gdd.md)
- **Quem decidiu:** a pessoa responsável (resposta "Liberar de vez docs/design", item 1 do log da sessão 2026-12-11-03, em "Decisões e porquês"); o
  mecanismo foi proposto pelo agente e aceito por ela (item 24 do mesmo log)

## Contexto

O varredor de dados (ADR 0013) acusa como indício sensível os termos de origem racial e de dado
genético. Os documentos de design falam de raças e de genética do jogo (raças originárias,
herança de tetos), que são ficção e não dado de pessoa. A cada edição, o varredor acusa os mesmos
indícios, e a pessoa responsável precisa liberar a leitura e o commit de novo. Até aqui não havia
exceção possível: as exceções da verificação `privacidade` só cobrem identificador (`arquivo:trecho`)
e arquivo não lido (`arquivo`).

## Opções consideradas

- **Liberar a cada sessão (como era).** Nada muda nas ferramentas; o aviso repetido ensina a
  ignorar o varredor.
- **Tirar a pasta da conferência.** Some o aviso, mas um CPF ou um e-mail que entre na pasta
  também passa.
- **Exceção por pasta e por rótulo de termo.** Uma linha libera só os indícios de um rótulo da
  lista de termos (por exemplo, `origem-racial-ou-etnica`) numa pasta. Achados, identificadores,
  os outros rótulos e os termos ligados a pessoa identificada continuam acusados.

## Decisão

As exceções da verificação `privacidade` aceitam a chave `pasta/ termo:<rótulo>`, que libera os
indícios de termo sensível daquele rótulo nos arquivos daquela pasta; `docs/design/` recebe essa
liberação para os rótulos `origem-racial-ou-etnica` e `genetica-ou-biometria`.

- As linhas ficam em `tools/excecoes/privacidade.txt`, com motivo, como toda exceção.
- O rótulo é o da lista `tools/termos-sensiveis.txt`. A pasta termina em `/`.
- A exceção não vale se o arquivo tiver identificador de pessoa no nível achado: aí o termo vira
  achado e continua acusado.

## Consequências

- Os documentos de design deixam de acusar indício a cada edição, e o `--so-achados` deixa de
  ser preciso para eles.
- Um termo racial ou genético de pessoa real que entre em `docs/design/` sem identificador
  passa sem aviso. A leitura humana na revisão do PR continua sendo a barreira.
- Os logs de sessão que citam as raças do jogo continuam acusando: a liberação é só da pasta de
  design.
- O formato novo entra no `README.md` de `tools/excecoes/` e no cabeçalho de `privacidade.txt`.

## Referências

- [ADR 0013](0013-barrar-dado-protegido-antes-do-servico-de-ia-e-do-git.md) e
  [guard rails](../processo/guard-rails.md), Seção 7.
