# IA na triagem de e-mails: regra primeiro, modelo depois

**Situação:** desenvolvido para a rotina de abastecimento.

**Problema.** Previsões de entrega, bloqueios e transferências chegam misturados a outros e-mails. Uma informação perdida atrasa a decisão sobre o estoque.

**O que fiz.** Defini os quatro eventos que importam (previsão, bloqueio, finalização e transferência) e desenvolvi a triagem em três camadas:

1. **Limpeza:** retira assinaturas, avisos legais e mensagens repetidas, e preserva pedidos, notas e datas.
2. **Regras fixas:** resolvem os casos claros, sem usar IA.
3. **IA com validação:** trata o que sobrou. Uma resposta fora do formato esperado é recusada.

**Decisão de produto.** A IA entra onde a regra não alcança. Isso reduz custo e deixa mais fácil explicar por que um e-mail recebeu aquela classificação.

**O que este caso mostra:** requisitos para IA, critérios de aceite, tratamento de exceções e controle de qualidade.
