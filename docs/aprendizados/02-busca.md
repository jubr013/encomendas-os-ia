# Passo 1 do RAG: busca por similaridade

**Data:** 01/12/2026
**Card:** #19

## O conceito

A pergunta passa pelo mesmo modelo de embeddings dos trechos e vira um vetor. Depois, o banco calcula a **distância** entre esse vetor e o de cada trecho, e devolve os mais próximos.

A distância usada é a de **cosseno**. Ela olha só para a direção dos vetores, não para o tamanho:

- **0:** mesma direção, ou seja, sentido muito parecido;
- **1:** direções perpendiculares, sem relação;
- **2:** direções opostas.

No pgvector, o operador é `<=>`. A consulta inteira cabe em uma linha de SQL: ordenar os trechos por `embedding <=> vetor_da_pergunta` e pegar os `k` primeiros.

## As decisões

| Decisão | Escolha | Por quê | Alternativa descartada |
|---|---|---|---|
| Distância | Cosseno (`<=>`) | Os vetores já vêm normalizados, e o sentido está na direção | Distância euclidiana (`<->`), que dá a mesma ordem com vetores normalizados, mas com números menos intuitivos |
| Prefixo da pergunta | `task: search result \| query: ...` | Formato oficial do `gemini-embedding-2` para buscas | Usar o mesmo prefixo dos documentos, o que quebra a assimetria que o modelo espera |
| `k` padrão | 5 | Mostra as melhores opções sem poluir, com 27 trechos | 10, que traria quase metade da base |
| Índice | Nenhum | Com 27 trechos, a busca exata compara tudo em milissegundos | HNSW, que só compensa com milhares de trechos |
| Versões | A busca lê `trechos_vigentes` | Versões antigas nunca aparecem | Filtrar a versão em cada consulta |

## O resultado

Quatro perguntas de teste, com o primeiro resultado conferido à mão:

| Pergunta | 1º resultado | Distância | Certo? |
|---|---|---:|---|
| "qual o prazo para um bolo com tema?" | Políticas, "Prazos mínimos" | 0,1766 | Sim |
| "quanto custa o brigadeiro?" | Tabela de preços, "Doces de festa" | 0,2371 | Sim |
| "voces entregam no parque imaginario?" | Políticas, "Entrega" | 0,2585 | Sim |
| "ja fizeram festa de 15 anos?" | Pedido P002, festa de 15 anos | 0,3031 | Sim |

Repare que as perguntas sem acento e com abreviações também funcionaram. Mesmo assim, quatro perguntas não são uma medida. O conjunto de referência do card #20 e as métricas do card #21 dizem o quanto a busca acerta de verdade.

## Experimento para Julia

**Objetivo:** sentir como a distância muda com a forma da pergunta.

1. Rode `python -m encomendas_os.busca "quanto custa o brigadeiro?" --k 3` e anote a distância do primeiro resultado.
2. Rode de novo com `"brigadero precinho"`, com erro de digitação e gíria. O primeiro resultado continua o mesmo? A distância aumentou quanto?
3. Rode com `"posso pagar no cartão?"`. Qual seção aparece em primeiro? Ela responde à pergunta?

**Pergunta para pensar:** se a distância do primeiro resultado for 0,45, o sistema deveria responder mesmo assim ou dizer que não sabe? Esse corte é uma decisão que aparece no passo 6 do roteiro.
