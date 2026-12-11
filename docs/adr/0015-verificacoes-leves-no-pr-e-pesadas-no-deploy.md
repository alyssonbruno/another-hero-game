# ADR 0015: Verificações leves no PR e pesadas no deploy

- **Status:** Aceita
- **Data:** 2026-12-11
- **Sessão:** [2026-12-11-01](../sessoes/2026-12-11-01-fundacao-do-jogo.md)
- **Quem decidiu:** a pessoa responsável, no pedido 3 da sessão ("manter as verificações pesadas
  no deploy; manter no ci a verificação de consistência do código e da estrutura das sessões").
  A régua que separa o leve do pesado e a divisão dos trabalhos são proposta do agente, que a
  pessoa responsável aceitou na sessão; a resposta está no log

## Contexto

O fluxo de integração contínua do modelo rodava a cada PR, em três sistemas, a suíte inteira de
testes das ferramentas (perto de 2.600 testes), mais um trabalho que instala tudo com `pip` e
roda a suíte de novo. Com o jogo, chegam verificações ainda mais caras: os testes do servidor
com o detector de condição de corrida e o motor Godot, que precisa ser baixado para importar o
projeto e rodar os testes do cliente. Rodar tudo isso a cada envio de um PR deixa a revisão lenta
e gasta minutos de máquina num trabalho que ainda vai mudar.

## Opções consideradas

- **Não fazer nada: tudo a cada PR.** O erro aparece mais cedo. Cada envio espera a parte mais
  lenta, em três sistemas.
- **Tudo só no deploy.** O PR fica rápido, mas chega ao ramo principal sem nenhuma conferência
  de máquina, nem a estrutura das sessões, que a regra do servidor exige.
- **Rodar o pesado por agenda (toda noite).** Pega o erro sem pesar no PR, mas o deploy pode sair
  de um commit que a agenda ainda não conferiu.
- **Leve no PR, pesado no deploy.** O PR confere o que é barato e objetivo. O deploy só sai
  depois do pesado. Escolhida.

## Decisão

As verificações se dividem em dois fluxos do serviço de hospedagem, pela régua a seguir.

- **Leve** é o que lê o código e a estrutura sem executar o produto e cabe numa máquina Linux:
  lint e formatação (Python, Go e GDScript), a análise estática e a compilação do Go, e todas as
  verificações de `tools/verificar.py`, que conferem as sessões, as ADRs, os índices, as skills,
  os links, as mensagens de commit, os dados protegidos e as versões. Entram também as
  verificações de processo e a instalação dos ganchos só com o Python, sem o uv.
- **Pesado** é o que executa testes, baixa um motor ou roda em mais de um sistema: a suíte de
  testes das ferramentas em Linux, macOS e Windows, a mesma suíte instalada com `pip` sem o uv,
  os testes do servidor com o detector de condição de corrida, e a importação e os testes do
  cliente no Godot sem tela.

O fluxo leve é `.github/workflows/verificar.yml`. Ele roda em todo PR, em todo envio para os
ramos de `ramos_protegidos` e à mão, e termina no resultado único que a regra do servidor exige.
O fluxo pesado é `.github/workflows/deploy.yml`. Ele roda à mão e em cada etiqueta de versão, e
termina num resultado único que libera o deploy. A etapa que publica o servidor e os pacotes do
jogo entra nesse fluxo, depois desse resultado, quando a hospedagem for decidida.

Os dois fluxos guardam as regras de segurança do modelo: permissão só de leitura, ações fixadas
pelo hash do commit, nada que venha de fora escrito dentro de um comando, nenhum segredo, tempo
máximo em cada trabalho e o repositório baixado sem guardar a credencial. Os testes de
`tests/test_ci.py` conferem os dois arquivos.

A [ADR 0012](0012-contornos-para-trabalhar-sem-o-uv-e-sem-terminal.md) continua valendo por
inteiro: o trabalho que roda os testes e as verificações sem o uv existe, agora no fluxo de
deploy, que também é integração contínua.

## Consequências

- O PR fica mais rápido. Em troca, um erro que só os testes pegam pode chegar ao ramo principal e
  aparecer só no deploy. O que reduz esse risco: o encerramento de cada sessão
  (`tools/sessao.py encerrar`) roda a suíte de testes no clone de quem trabalha, e a pessoa
  responsável pode disparar o fluxo pesado à mão num PR antes de mesclar.
- Uma quebra que só acontece no Windows ou no macOS aparece só no deploy.
- O deploy não sai se qualquer verificação pesada reprovar.
- A regra do servidor continua exigindo só o resultado `Portão`, do fluxo leve.
- O documento dos guard rails, o de contornos e o `README.md` passam a descrever os dois fluxos.
- Mover uma verificação de um lado para o outro é aplicar a régua desta ADR, sem ADR nova. Mudar a
  régua pede ADR nova.

## Referências

- Log da sessão [2026-12-11-01](../sessoes/2026-12-11-01-fundacao-do-jogo.md), pedido 3.
- [ADR 0009](0009-guard-rails-em-camadas.md): a integração contínua como uma das camadas de
  proteção.
- [ADR 0012](0012-contornos-para-trabalhar-sem-o-uv-e-sem-terminal.md): o trabalho sem o uv.
- [ADR 0014](0014-servidor-em-go-e-cliente-em-godot.md): a pilha que traz Go e Godot.
