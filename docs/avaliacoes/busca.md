# Avaliação da busca

- **Data:** 01/12/2026
- **Modelo de embeddings:** `gemini-embedding-2`
- **Dimensão:** 768
- **Divisão:** uma seção `##` por trecho no Markdown; uma linha por trecho no JSONL
- **Perguntas:** 24
- **MRR:** conta só os 5 primeiros resultados

## Médias

| Grupo | Perguntas | recall@1 | recall@3 | recall@5 | MRR |
|---|---:|---:|---:|---:|---:|
| Geral | 24 | 0.917 | 1.000 | 1.000 | 1.000 |
| direta | 7 | 0.857 | 1.000 | 1.000 | 1.000 |
| erro_digitacao | 5 | 0.900 | 1.000 | 1.000 | 1.000 |
| sinonimo | 7 | 0.929 | 1.000 | 1.000 | 1.000 |
| valor_exato | 5 | 1.000 | 1.000 | 1.000 | 1.000 |

## Por pergunta

| Id | Tipo | Pergunta | Primeiro acerto |
|---|---|---|---|
| R01 | direta | Quais sabores de bolo vocês fazem? | 1 |
| R02 | direta | Quanto custa o quilo do bolo red velvet? | 1 |
| R03 | direta | Com quantos dias de antecedência preciso encomendar um bolo temático? | 1 |
| R04 | direta | Vocês atendem no domingo? | 1 |
| R05 | direta | Aceitam cartão de crédito? | 1 |
| R06 | direta | Vocês fazem bolo de pote? | 1 |
| R07 | direta | Já fizeram bolo para um jantar de noivado? | 1 |
| R08 | sinonimo | Vocês têm docinhos para festa? | 1 |
| R09 | sinonimo | Precisa pagar alguma coisa adiantado? | 1 |
| R10 | sinonimo | Se eu desistir da encomenda, recebo o dinheiro de volta? | 1 |
| R11 | sinonimo | Podem fazer um bolo do Homem-Aranha? | 1 |
| R12 | sinonimo | O bolo de ninho precisa ficar na geladeira? | 1 |
| R13 | sinonimo | Já fizeram algo para um chá de fraldas? | 1 |
| R14 | sinonimo | Já montaram mesa de doces para casamento? | 1 |
| R15 | valor_exato | Qual doce custa R$ 2,60? | 1 |
| R16 | valor_exato | Quanto é a entrega na zona 2? | 1 |
| R17 | valor_exato | Qual é o pedido mínimo de bolo em quilos? | 1 |
| R18 | valor_exato | Teve algum pedido de R$ 665? | 1 |
| R19 | valor_exato | Quanto custa o topo de papel? | 1 |
| R20 | erro_digitacao | qnto custa o cupcak? | 1 |
| R21 | erro_digitacao | entregam no jardim ficticio? | 1 |
| R22 | erro_digitacao | tem descont pra encomenda grande? | 1 |
| R23 | erro_digitacao | ja fizeram festa com tema safari? | 1 |
| R24 | erro_digitacao | quantos brigadeiro no minimo? | 1 |
