# Sessão 2026-12-11-03: Pendências do GDD v0.2 e da arquitetura

- **Data:** 2026-12-11
- **Situação:** encerrada
- **Ramo:** `claude/zen-hamilton-ezyxij`
- **Commit base:** `190926422ca3`
- **Log anterior:** [2026-12-11-02 (conflito-com-o-ramo-principal)](2026-12-11-02-conflito-com-o-ramo-principal.md)
- **Participantes:** a pessoa responsável e um agente de IA (Claude Opus 5.5, no Claude Code em sessão na nuvem); o rodapé dos commits identifica a ferramenta

Os commits desta sessão levam o rodapé `Sessao: 2026-12-11-03`.

## Pedidos

1. > Abra uma nova sessão. Vamos resolver as pendências apontadas no GDD v0.2, me apresente cada
   > pendência e as recomendações possíveis, com prós e contras. Sugira os cálculos sempre com
   > base na didática da implementação.

## Objetivo

Apresentar cada decisão pendente do GDD v0.2 (D-01, D-02, D-04 a D-16 e as metas da Seção 8.6) e
do guia de arquitetura (A1 a A5), com opções, prós e contras e cálculos na forma inteira da
implementação, medidos por simulação; registrar as respostas da pessoa responsável e levá-las ao
GDD.

## Contexto herdado

- O PR #2 (sessões 2026-12-11-01 e 2026-12-11-02) foi mesclado: o ramo da sessão partiu de
  `origin/main` em `190926422ca3`, sem diferença.
- O painel deixou como "(perguntar)": D-01, D-02 e as metas da Seção 8.6; A1 a A5; D-04 a D-16;
  e a liberação permanente dos documentos de design no varredor de dados. Esta sessão trata de
  todas.
- O varredor acusou 9 indícios em `docs/design/` (GDD: linhas 67, 98, 141, 143, 183, 191, 360,
  375; guia de arquitetura: linha 52), da categoria sensível (origem racial e dado genético), os
  mesmos da sessão 2026-12-11-01. Os arquivos só foram lidos depois da liberação (ver
  "Decisões e porquês").
- Seguem abertas e fora desta sessão: a proteção do ramo principal no servidor.

## O que foi feito

- [`docs/design/simulacao/decisoes_lab.py`](../design/simulacao/decisoes_lab.py): laboratório das
  decisões pendentes, com as fórmulas na forma inteira do GDD. Mede quatro modelos de velhice
  (D-01), a Sorte exata por programação dinâmica e por dinastia (META-04) e o TTK e a vitória por
  raça com o ATB por eventos (D-02, META-03, META-05). Saída em
  [`decisoes_resultados.txt`](../design/simulacao/decisoes_resultados.txt).
- [`docs/design/PENDENCIAS.md`](../design/PENDENCIAS.md): cada pendência do GDD e da arquitetura
  com opções, prós e contras, cálculo e recomendação.
- ADRs aceitas: [0017](../adr/0017-simulador-duplo-em-gdscript-e-go-com-vetores-ouro.md)
  (simulador duplo, A1), [0018](../adr/0018-hospedagem-portavel-entre-aws-e-magalu-cloud.md)
  (hospedagem portável, A2), [0019](../adr/0019-arte-e-som-gerados-no-desenvolvimento-com-curadoria.md)
  (arte e som no desenvolvimento, A3), [0020](../adr/0020-audio-gerado-no-gcp.md) (áudio no GCP,
  A4), [0021](../adr/0021-comunicacao-por-grpc-com-protobuf.md) (gRPC com protobuf, A5),
  [0022](../adr/0022-assets-nome-e-marca-sob-cc-by-nc-4-0.md) (CC BY-NC 4.0 nos assets, D-14) e
  [0023](../adr/0023-liberar-termos-de-ficcao-em-docs-design-no-varredor.md) (liberação dos termos
  de ficção em `docs/design/`).
- Varredor de dados: chave de exceção `pasta/ termo:<rótulo>` em `tools/dados_sensiveis.py`, com
  teste em `tests/test_dados_sensiveis.py` e as duas linhas de `docs/design/` em
  `tools/excecoes/privacidade.txt` (guard rail, pedido expresso, commit próprio).
- [GDD v0.3](../design/GDD.md): metas com valores; R-FAM-04 e R-FAM-09 novas (D-01); R-ATR-02 e
  fórmulas 8.1 a 8.3 novas (D-02); tabela 8.4 em `1/2^d`; R-SYNC-03 (fusão), R-ACC-02, R-FAM-02,
  R-PRF-04, R-HIT-03, R-SOR-01, R-MON-06 e as Seções 8.7 (drop) e 8.8 (curva de XP); Seção 11 com
  a situação de cada decisão e a nova D-17.
- [Guia de arquitetura v0.3](../design/ARQUITETURA.md): A1 a A5 decididas, AWS ou Magalu Cloud,
  gRPC com protobuf, áudio no GCP, janela por aparelho.
- A análise ganhou a coluna "Decisão do autor".

## Em andamento

Nada.

## Decisões e porquês

**Decisões da pessoa responsável**

1. Indícios do varredor em `docs/design/`: pergunta "O varredor de dados acusa 9 indícios em
   docs/design/GDD.md […] e em docs/design/ARQUITETURA.md […]. Posso ler os dois arquivos?",
   com as opções "Liberar nesta sessão" (recomendada), "Liberar de vez docs/design" e "Quero
   conferir antes". Resposta: "Liberar de vez docs/design".
2. Escopo: pergunta "O que entra nesta sessão?", com as opções "Só o GDD" (recomendada) e "GDD e
   arquitetura". Resposta: "GDD e arquitetura".

3. Metas da Seção 8.6: proposta META-01 velhice de 3 a 6 níveis (máx. 10), META-02 0% de imortais,
   META-03 4 a 8 ações, META-04 Sorte 900‰ para ~1%, META-05 ≤ 10 p.p., META-07 nova (cotas iguais
   ±20%), com as opções "Aceitar como proposto" (recomendada), "Velhice mais longa" e "Sorte 900
   mais rara" ("Igual, mas META-04 com Sorte 900‰ para ~0,1% (lendária). Leva à tabela 1/2^d").
   Resposta: "Sorte 900 mais rara".
4. D-01: opções "(b+c) normaliza e cresce" (recomendada), "(a) Longevidade separada", "(b) só risco
   crescente" e "(c) só normalização". Resposta: "(b+c) normaliza e cresce".
5. D-02: opções "(4) base por nível" (recomendada), "(2) PoderBase por nível" e "(1) Dano
   quadrático". Resposta: "(4) base por nível".
6. D-04: opções "Manter e exibir" (recomendada), "Manter e esconder" e "Uma ação por tick".
   Resposta: "Manter e exibir".
7. D-05: opções "Pendente, decrescente" (recomendada), "Pendente, linear" e "Só online". Resposta:
   "Pendente, decrescente".
8. D-06: opções "Uniforme + validação" (recomendada), "Tabela discreta" e "Uniforme, sem recusa".
   Resposta: "Uniforme + validação".
9. D-07: opções "Três faixas" (recomendada), "Nenhuma pista" e "Aviso a cada subida". Resposta:
   "Três faixas".
10. D-08: opções "Aceitar o pacote" (recomendada), "Sem divórcio" e "Sem limite por par". Resposta:
    "Aceitar o pacote".
11. D-10: opções "Janela única por conta" (recomendada), "Janela por personagem" e "Fusão de
    diários". Resposta: "Fusão de diários".
12. D-11: opções "Perde-se" (recomendada), "10% para os filhos" e "Moeda de legado". Resposta:
    "Perde-se".
13. D-12: opções "3 + reposição" (recomendada), "Só na criação", "Livre com vaga" e "Um por
    semana". Resposta: "Livre com vaga".
14. D-15: opções "Constante após o 10" (recomendada), "Linear 100×n" e "Exponencial". Resposta:
    "Constante após o 10".
15. D-13: opções "18+, depois da leitura" (recomendada), "12+ com limites", "Livre" e "Só depois da
    leitura". Resposta: "18+, depois da leitura".
16. D-14: opções "Misto" (recomendada), "Tudo reservado", "Tudo CC BY" e "Arte em CC BY-NC".
    Resposta: "Tudo em CC BY-NC".
17. D-16: opções "Grátis + cosméticos" (recomendada), "Pago", "Anúncios com prêmio" e "Vender
    vagas". Resposta: "Grátis + cosméticos".
18. A1 a A5: opções "Aceitar as cinco" (recomendada), "Aceitar, menos A2" e "Discutir uma a uma".
    Resposta: "O padrão de hospedagem é AWS ou Magalu Cloud; os áudios serão gerados no GCP; Usar o
    protobuf como protocolo de comunicação".
19. Esclarecimento da D-14: pergunta "O que entra no \"tudo\"?", com as opções "Arte, áudio, nome e
    marca" (recomendada), "Assets e textos" e "Inclusive o código". Resposta: "Arte, áudio, nome e
    marca".
20. Esclarecimento da A2: pergunta "Qual das duas, ou as duas?", com as opções "Portável nas duas"
    (recomendada), "AWS" e "Magalu Cloud". Resposta: "Portável nas duas".
21. Esclarecimento da A5: pergunta "Em que transporte?", com as opções "Protobuf sobre HTTPS"
    (recomendada) e "gRPC". Resposta: "gRPC".
22. Esclarecimento da A4, A1 e A3: pergunta "Como fecho?", com as opções "Todo áudio no GCP"
    (recomendada: SFX com Stable Audio Open Small numa máquina do GCP, síntese procedural e CC0; A1
    e A3 aceitas como recomendadas), "Só serviços do Google" e "A1 e A3 ficam abertas". Resposta:
    "Todo áudio no GCP".
23. Aceite das ADRs 0017 a 0022: pergunta "Aceita as seis ADRs das suas decisões?", com as opções
    "Aceito as seis" (recomendada) e "Quero ler antes". Resposta: "Aceito as seis".
24. Liberação do varredor (ADR 0023): pergunta, com o formato `pasta/ termo:<rótulo>` e as duas
    linhas propostas para `tools/excecoes/privacidade.txt`, "Posso gravar e aceitar a ADR 0023?",
    com as opções "Sim, gravar e aceitar" (recomendada), "Gravar, ADR Proposta" e "Não mexer
    agora". Resposta: "Sim, gravar e aceitar".

**Escolhas do agente**

- Abrir a sessão no ramo imposto pelo ambiente (`--ramo-atual`) (escolha do agente): o ambiente
  só deixa enviar para `claude/zen-hamilton-ezyxij`.
- Criar a opção (4) da D-02, base por nível (escolha do agente): as três opções do GDD v0.2
  consertavam o TTK, mas deixavam uma raça vencendo 67% a 75% dos duelos.
- Comportamento provisório da fusão de diários (escolha do agente): até a D-17, o servidor recusa
  o lote que conflita com o estado já aceito, como manda a R-SYNC-07. É o comportamento mais
  seguro e se desfaz quando a D-17 for decidida.
- Uma ADR para cada dúvida de arquitetura (escolha do agente): a ADR 0014 manda que cada uma vire
  ADR própria. As decisões de design do GDD ficam no GDD, com o histórico de versões, e não viram
  ADR: são regras de jogo, não estrutura do repositório.
- Nome do pacote protobuf `jogo.v1` e pasta `server/api/proto/` (escolha do agente).

## Verificação

**Verificado**

- `uv run ruff check .`: "All checks passed!"; `uv run ruff format --check .`: 129 arquivos já
  formatados.
- `uv run pytest`: 2634 passaram e 3 foram pulados (grupo opcional `tabelas`), inclusive o teste
  novo da chave `pasta/ termo:<rótulo>`.
- `uv run python tools/verificar.py --base origin/main`: 18 verificações, 0 reprovações, 0 avisos.
- `uv run python tools/dados_sensiveis.py docs/design`: "Nada encontrado (7 arquivos)" depois da
  liberação; antes, 9 indícios.
- `uv run python docs/design/simulacao/decisoes_lab.py` (semente 42) gerou
  `decisoes_resultados.txt`; os números do GDD v0.3 e da análise foram copiados dessa saída e
  conferidos contra ela.
- A velhice esperada de 3,66 níveis da D-01 foi conferida à mão (soma das chances de sobreviver)
  e bate com o lab.

**Não verificado**

- A META-05 (equilíbrio entre raças): o lab usa duelos 1v1 sem habilidades e com o melhor par de
  atributos de cada raça, uma suposição; o número de verdade depende das habilidades.
- Os fatos externos citados nas ADRs como "a conferir": cliente gRPC para o Godot e HTTP/2 em
  Android e iOS (ADR 0021), serviços da Magalu Cloud (ADR 0018) e se a CC BY-NC 4.0 cobre marca
  (ADR 0022). Nenhuma fonte foi lida nesta sessão.
- A Lei 15.211/2025 e o guia da classificação indicativa (D-13): não lidos.
- A integração contínua do PR desta sessão, que roda depois do envio.

## Problemas e lições

- **Consertar o TTK revelou raças dominantes.** Nas opções do GDD para a D-02, uma raça vence de
  67% a 75% dos duelos: os Fluvianos (VEL 3) quando o dano é linear, os Terranos (FOR 3) quando é
  quadrático. A "soma 14" iguala os tetos, mas não o valor de cada atributo, que depende da
  fórmula. A opção (4), base por nível, foi criada nesta sessão para isso e reduz o problema sem
  resolvê-lo (META-05 segue reprovada).
- **A herança de Sorte pesa pouco.** No lab, as dinastias chegam ao equilíbrio em duas gerações,
  e o pareamento seletivo quase não muda o resultado: a divisão por 4 da R-GEN-07 corta pela
  metade a Sorte somada dos pais.
- **Commit com indício sem olhar o código de saída.** O commit da mudança do varredor (`8cbc657`)
  foi encadeado ao `--preparados` sem conferir o resultado, que trazia indícios. Conferidos
  depois: são o vocabulário do próprio varredor e dos testes (os mesmos da versão anterior) e o
  texto desta sessão sobre as categorias; nenhum dado de pessoa. Lição (repetida da sessão
  2026-12-11-01): rodar o varredor sozinho e olhar o resultado antes do commit.
- **Respostas fora das opções.** Três respostas (D-14, A1 a A5) vieram em texto livre e pediram
  uma rodada de esclarecimento antes de virar ADR. Perguntar de novo custou uma mensagem e evitou
  ler "tudo em CC BY-NC" como incluindo o código.

## Pendências

- [ ] (responsável) Revisar e mesclar o PR desta sessão.
- [ ] (responsável) Decidir a D-17, as regras da fusão de diários: ordem dos lotes, personagem
  jogado em dois aparelhos, item gasto duas vezes, Level Up resolvido por um lote enquanto o outro
  usava os atributos antigos (perguntar).
- [ ] (agente) Ler, com a skill `pesquisar-com-fontes`, a Lei 15.211/2025 e o guia da
  classificação indicativa, e levar à pessoa responsável a decisão final da D-13 (perguntar).
- [ ] (agente) Antes do cliente de rede, conferir um cliente gRPC para o Godot (licença pela
  ADR 0007, HTTP/2 em Android e iOS), como pede a ADR 0021.
- [ ] (agente) Conferir com fontes os serviços de contêiner, PostgreSQL gerenciado e
  armazenamento S3 da Magalu Cloud (ADR 0018).
- [ ] (agente) Conferir no texto da CC BY-NC 4.0 se ela cobre direitos de marca e levar o
  resultado à pessoa responsável (ADR 0022) (perguntar).
- [ ] (responsável) O lore pede Silvanos longevos? Com a D-01, as quatro raças vivem o mesmo; um
  ajuste racial precisa caber na META-07 (perguntar).
- [ ] (responsável) Especificar as habilidades de profissão (GDD, Seção 10, item 7) e medir de
  novo a META-05 com o simulador real.
- [ ] (responsável) Ligar a proteção do ramo principal no servidor (pendência anterior).

## Como desfazer

A sessão entra no ramo principal por um commit de merge. Para desfazê-la, numa sessão nova:

```bash
git revert -m 1 <commit de merge desta sessão>
```

Isso cria um commit de reversão. Nada do histórico é apagado.

Operação externa: a abertura do PR desta sessão no serviço de hospedagem, em rascunho. Para
desfazer, a pessoa responsável fecha o PR sem mesclar.
