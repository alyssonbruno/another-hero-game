# Sessão 2026-12-11-03: Pendências do GDD v0.2 e da arquitetura

- **Data:** 2026-12-11
- **Situação:** aberta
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

## Em andamento

- Apresentar as pendências à pessoa responsável e registrar as respostas.
- Propor a forma da liberação permanente de `docs/design/` no varredor.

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

## Verificação

<!-- preencher: em "Verificado", o que foi conferido, como e com que resultado (comando e contagem). Em "Não verificado", o que ficou sem conferir e por quê. -->

**Verificado**

-

**Não verificado**

-

## Problemas e lições

- **Consertar o TTK revelou raças dominantes.** Nas opções do GDD para a D-02, uma raça vence de
  67% a 75% dos duelos: os Fluvianos (VEL 3) quando o dano é linear, os Terranos (FOR 3) quando é
  quadrático. A "soma 14" iguala os tetos, mas não o valor de cada atributo, que depende da
  fórmula. A opção (4), base por nível, foi criada nesta sessão para isso e reduz o problema sem
  resolvê-lo (META-05 segue reprovada).
- **A herança de Sorte pesa pouco.** No lab, as dinastias chegam ao equilíbrio em duas gerações,
  e o pareamento seletivo quase não muda o resultado: a divisão por 4 da R-GEN-07 corta pela
  metade a Sorte somada dos pais.

## Pendências

<!-- preencher: itens "- [ ] (responsável) ..." ou "- [ ] (agente) ...". A pergunta que espera decisão leva "(perguntar)" e é feita no começo da sessão seguinte. Escreva "Nenhuma." se não houver. -->

## Como desfazer

A sessão entra no ramo principal por um commit de merge. Para desfazê-la, numa sessão nova:

```bash
git revert -m 1 <commit de merge desta sessão>
```

Isso cria um commit de reversão. Nada do histórico é apagado.

<!-- preencher: operações com efeito fora do repositório (publicar, enviar, gastar, apagar) e como reverter cada uma, ou "Nenhuma operação externa." -->
