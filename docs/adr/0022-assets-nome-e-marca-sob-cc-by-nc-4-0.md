# ADR 0022: Assets, nome e marca sob CC BY-NC 4.0

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-03](../sessoes/2026-12-11-03-pendencias-do-gdd.md)
- **Quem decidiu:** a pessoa responsável (respostas "Tudo em CC BY-NC" e "Arte, áudio, nome e marca",
  itens 16 e 19 de o log da sessão 2026-12-11-03, em "Decisões e porquês")

## Contexto

O código é MIT (ADR 0014) e os textos são CC BY 4.0 (ADR 0010). Faltava a licença dos assets
(arte e áudio), do nome e da marca do jogo (GDD, D-14). O jogo é produto comercial e também
material de aula.

## Opções consideradas

- **Tudo reservado.** Protege o produto; as aulas não podem reusar a arte.
- **Tudo em CC BY.** Máxima didática; qualquer um pode publicar um clone nas lojas com a arte.
- **Misto.** Nome, marca e arte final reservados; um pacote de arte didática em CC BY.
- **CC BY-NC 4.0 para arte, áudio, nome e marca.** Uso livre em aulas e estudos, com crédito;
  uso comercial só com permissão do autor.

## Decisão

Arte, áudio, nome e marca do jogo ficam sob a licença CC BY-NC 4.0. O código continua MIT e os
textos continuam CC BY 4.0.

- A pasta `assets/`, quando existir, traz um arquivo de licença próprio com a CC BY-NC 4.0, e o
  `LICENSES.md` previsto pelo guia de arquitetura lista os assets e os modelos usados.
- A ADR 0007 trata das dependências do projeto, não dos materiais que o projeto publica; esta
  decisão não muda aquela regra.

## Consequências

- Professores e alunos podem reusar a arte e o áudio em aulas, com crédito; lojas e clones
  comerciais precisam de permissão.
- "Não comercial" tem casos de fronteira (curso pago, vídeo monetizado). Dúvidas assim vão para
  o autor.
- **A conferir antes de publicar:** se a CC BY-NC 4.0 cobre direitos de marca. Se não cobrir, o
  nome e a marca precisam de uma regra à parte (por exemplo, registro e política de uso de
  marca), e isso volta à pessoa responsável.
- Asset de terceiros (bancos CC0, modelos de IA) segue a licença dele e é listado à parte.

## Referências

- [ADR 0010](0010-licencas-do-modelo-mit-e-cc-by.md) e
  [ADR 0014](0014-servidor-em-go-e-cliente-em-godot.md).
- [GDD](../design/GDD.md), nota inicial e D-14.
