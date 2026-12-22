# Demonstração: controle de validade

Cenário fictício e dados sintéticos. Precisa só do Python 3, sem instalar nada.

```bash
python validade.py              # gera painel.html
python testes/test_validade.py  # roda os 12 testes
```

![Painel com os lotes ordenados por risco](painel.png)

| Arquivo | Conteúdo |
|---|---|
| [validade.py](validade.py) | Regras de risco, remanejamento, decisão e indicador |
| [testes/test_validade.py](testes/test_validade.py) | Testes, um grupo por história de usuário |
| [dados/](dados) | Lotes, consumo e decisões inventados |

## Limites conhecidos

- Usa consumo médio constante. Sazonalidade e picos ficaram de fora.
- As decisões são lidas de um arquivo. Não há login nem banco de dados.
- É um exercício de requisitos. Não use para decidir sobre estoque real.
