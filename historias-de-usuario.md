# Cinco histórias de usuário: controle de validade

Cenário fictício: Hospital Horizonte, com uma farmácia central e três unidades. Nenhum dado, tela ou documento real foi usado.

**Problema.** A equipe descobre tarde que um lote não será consumido antes de vencer. Quando percebe, já não há tempo para enviá-lo a uma unidade que o usaria.

**Resultado esperado.** Todo lote de risco alto com uma decisão registrada enquanto ainda há tempo de agir.

**Ordem de entrega.** 3, 1, 2, 4 e 5. A história 3 vem primeiro porque uma lista feita com dado antigo leva a uma decisão errada.

## Regras de negócio

| Regra | Definição |
|---|---|
| RN1 | O consumo atende primeiro o lote que vence antes (FEFO). |
| RN2 | Sobra prevista = saldo do lote menos o que a unidade deve consumir dele até o vencimento. |
| RN3 | Risco alto: há sobra prevista e o lote vence em até 90 dias. Risco médio: há sobra e o prazo é maior. |
| RN4 | Item sem consumo cadastrado aparece como "sem consumo", nunca como risco baixo. |
| RN5 | O destino só recebe o que consegue usar até 7 dias antes do vencimento, depois do próprio estoque. |
| RN6 | Lote vencido nunca é sugerido para remanejamento. |

Os prazos de 90 e 7 dias são hipóteses do cenário. Em um projeto real, a equipe de farmácia os define.

## História 1: ver primeiro o lote que precisa de decisão

**Como** farmacêutico do abastecimento, **quero** ver os lotes ordenados pelo risco de sobra, **para** agir antes do vencimento nos que não serão consumidos.

```gherkin
Cenário: lote com sobra prevista
  Dado um lote com 100 unidades que vence em 10 dias
  E um consumo de 5 unidades por dia
  Quando abro a lista de validade
  Então o lote aparece com risco alto e sobra prevista de 50 unidades

Cenário: item sem consumo cadastrado
  Dado um lote de um item sem consumo cadastrado
  Quando abro a lista de validade
  Então o lote aparece como "sem consumo", com a orientação de conferir o cadastro
```

## História 2: saber para onde enviar a sobra

**Como** farmacêutico do abastecimento, **quero** receber uma sugestão de destino e quantidade, **para** não transferir o problema para outra unidade.

```gherkin
Cenário: destino com capacidade de uso
  Dado um lote com sobra prevista em uma unidade
  E outra unidade que consome o item além do próprio estoque
  Quando consulto o lote
  Então a quantidade sugerida não passa do que o destino consegue usar até 7 dias antes do vencimento

Cenário: nenhuma unidade consegue usar
  Dado um lote com sobra prevista
  E nenhuma outra unidade com capacidade de uso
  Quando consulto o lote
  Então vejo "Sem destino: decidir com a equipe"
```

## História 3: não decidir com dado antigo

**Como** farmacêutico do abastecimento, **quero** ser avisado quando a base não é do dia, **para** não remanejar um lote que já saiu do estoque.

```gherkin
Cenário: base desatualizada
  Dado que a última base recebida é de ontem
  Quando peço a análise de hoje
  Então a análise é cancelada e a mensagem informa a data da base e o próximo passo

Cenário: base do dia
  Dado que a base recebida é de hoje
  Quando peço a análise
  Então a análise segue normalmente
```

## História 4: saber quem decidiu e por quê

**Como** coordenação da farmácia, **quero** que cada decisão tenha responsável e motivo, **para** explicar a conduta em uma auditoria sem depender da memória da equipe.

```gherkin
Cenário: mudança de decisão
  Dado um lote com a decisão "remanejar"
  Quando registro "priorizar uso", com responsável e motivo
  Então as duas decisões ficam no histórico, na ordem em que ocorreram

Cenário: motivo em branco
  Dado um lote de risco alto
  Quando tento salvar uma decisão sem motivo
  Então a decisão não é salva e o sistema pede o motivo
```

## História 5: acompanhar se o risco está sendo tratado

**Como** gestor de suprimentos, **quero** ver o percentual de lotes de risco alto com decisão, **para** cobrar ação enquanto ainda há tempo.

```gherkin
Cenário: parte dos lotes tratada
  Dado que existem 3 lotes de risco alto
  E que 2 deles têm decisão registrada
  Quando abro o painel
  Então o indicador mostra 67%

Cenário: nenhum lote de risco alto
  Dado que não existe lote de risco alto
  Quando abro o painel
  Então o indicador mostra "Não se aplica", e não 0%
```

## Como saber se funcionou

| Medida | Como calcular | Para que serve |
|---|---|---|
| Risco tratado | Lotes de risco alto com decisão ÷ total de lotes de risco alto | Mostra se a equipe agiu |
| Perda por validade | Unidades vencidas ÷ unidades recebidas no período | Mostra se a ação evitou perda |
| Sugestões recusadas | Sugestões recusadas ÷ sugestões feitas, por motivo | Mostra onde a regra precisa mudar |

## Fora da primeira versão

- Transferência automática no ERP: a decisão continua com a equipe.
- Valor financeiro das perdas: depende de uma base de custos conferida.

As regras estão implementadas em [demo/validade.py](demo/validade.py) e cobertas pelos [testes](demo/testes/test_validade.py).
