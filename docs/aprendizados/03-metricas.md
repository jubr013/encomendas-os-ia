# Passo 2 do RAG: medir a busca

**Data:** 01/12/2026
**Cards:** #20 e #21

## O conceito

Para saber se a busca é boa, é preciso um **gabarito**: perguntas com as respostas certas marcadas antes de olhar o resultado. Depois, duas métricas resumem o desempenho.

- **recall@k:** das respostas certas de uma pergunta, quantas apareceram entre os `k` primeiros resultados. Se há 2 respostas certas e só 1 apareceu, o recall é 0,5.
- **MRR** (*mean reciprocal rank*): olha a posição da **primeira** resposta certa. Na 1ª posição, vale 1; na 2ª, vale 1/2; na 3ª, 1/3; se não aparece nos 5 primeiros, vale 0. O MRR é a média disso entre as perguntas.

O recall diz se a resposta **está lá**; o MRR diz se ela está **no topo**.

## As decisões

| Decisão | Escolha | Por quê | Alternativa descartada |
|---|---|---|---|
| Como marcar a resposta | Arquivo mais um texto que só aparece na parte certa | Continua valendo se a divisão em trechos mudar | `id` ou posição do trecho, que mudam a cada reindexação |
| Mais de uma resposta certa | Todas entram no gabarito | Sem isso, a busca seria punida por trazer uma resposta certa que não estava marcada | Reescrever as perguntas para terem uma resposta só |
| Valores de `k` | 1, 3 e 5 | 5 é o padrão da busca; 1 mostra se o topo já acerta | Só 5, que esconde problemas de ordem |
| Limite do MRR | 5 primeiros resultados | Igual ao que a busca mostra por padrão | Sem limite, o que daria crédito a respostas que ninguém veria |

A revisão de Julia mudou o gabarito antes da medição. A pergunta R13 deixou de citar "chá revelação", que não tinha resposta nos dados, e R01, R06 e R08 ganharam a seção da tabela de preços como segunda resposta certa.

## O resultado

Primeira medição, guardada em `docs/avaliacoes/busca.md`:

| Grupo | Perguntas | recall@1 | recall@3 | recall@5 | MRR |
|---|---:|---:|---:|---:|---:|
| Geral | 24 | 0,917 | 1,000 | 1,000 | 1,000 |

Como ler:

- **MRR 1,000:** todas as perguntas trouxeram uma resposta certa em 1º lugar, inclusive as com erro de digitação e as com sinônimos.
- **recall@1 0,917 não é erro:** quatro perguntas (R01, R06, R08 e R24) têm duas respostas certas. Com k = 1, só uma cabe, então elas valem no máximo 0,5. É o teto possível para este gabarito.
- **recall@3 1,000:** as duas respostas aparecem até a 3ª posição sempre.

**O ponto mais importante:** a busca está no teto deste gabarito. Com só 27 trechos e perguntas que têm uma resposta clara, os próximos passos do roteiro (divisão, busca híbrida, reranking) não teriam como mostrar ganho. Antes de otimizar, o gabarito precisa ficar mais difícil: mais documentos, perguntas ambíguas e perguntas que misturam dois assuntos.

## Experimento para Julia

**Objetivo:** ver a métrica reagir.

1. Em `data/confeitaria_ficticia/referencia_busca.jsonl`, escreva uma pergunta nova, difícil de propósito, como "posso levar o bolo hoje à noite?" (mistura horário de funcionamento e prazo mínimo). Marque como respostas certas as seções "Funcionamento" e "Prazos mínimos" de `politicas.md`.
2. Rode `pytest tests/test_referencia_busca.py` para conferir o formato.
3. Rode `python -m encomendas_os.avaliacao` e abra `docs/avaliacoes/busca.md`. O recall@1 e o recall@3 dessa pergunta mudaram como você esperava?
4. Desfaça com `git checkout -- data/confeitaria_ficticia/referencia_busca.jsonl docs/avaliacoes/busca.md`.

**Pergunta para pensar:** se uma mudança subir o recall@3 de 0,80 para 0,85 em 24 perguntas, isso é ganho real ou sorte? Com poucas perguntas, uma única pergunta muda a média em 0,04.
