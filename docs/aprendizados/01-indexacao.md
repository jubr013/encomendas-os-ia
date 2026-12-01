# Passo 1 do RAG: indexação

**Data:** 01/12/2026
**Card:** #18

## O conceito

RAG significa buscar trechos relevantes antes de pedir uma resposta ao modelo. Para buscar por significado, e não só por palavras iguais, cada trecho vira um **vetor**: uma lista de números que representa o sentido do texto. Textos parecidos geram vetores que apontam para direções parecidas.

Indexar é preparar essa busca:

1. **Dividir** cada documento em trechos.
2. **Gerar** um vetor para cada trecho, com o modelo de embeddings.
3. **Gravar** trecho e vetor no banco, para consultar depois.

## As decisões

| Decisão | Escolha | Por quê | Alternativa descartada |
|---|---|---|---|
| Modelo de embeddings | `gemini-embedding-2` | O mais recente; normaliza sozinho os vetores menores | `gemini-embedding-001`, que exige normalizar no código |
| Tamanho do vetor | 768 | Recomendado pelo Google e dentro do limite de 2.000 dimensões dos índices do pgvector | 3072, que é o padrão do modelo mas passa desse limite |
| Divisão do Markdown | Uma seção `##` por trecho | Cada seção já trata de um assunto | Pedaços de tamanho fixo, que podem cortar uma regra no meio |
| Divisão dos pedidos | Uma linha do `.jsonl` por trecho, com o JSON como está | Começar simples e medir antes de mudar | Converter cada pedido em frase |
| Título no vetor | `title: {título} \| text: {trecho}` | Formato oficial; dá contexto a seções curtas | `title: none` |
| Versões | A busca usa a visão `trechos_vigentes`, que mostra só o documento mais recente de cada arquivo | Mantém o histórico sem misturar versões na busca | Apagar a versão anterior |

Duas armadilhas encontradas:

- **Vetor agregado:** no `gemini-embedding-2`, uma lista de textos soltos gera **um único** vetor. Cada trecho precisa ir em um `Content` próprio, e o código recusa a resposta se a contagem não bater.
- **Quebras de linha:** o Windows usa `\r\n` e o Linux usa `\n`. O texto é normalizado antes do hash; sem isso, o mesmo arquivo pareceria outra versão em cada sistema.

## O resultado

Primeira indexação real, em 01/12/2026:

| Arquivo | Trechos |
|---|---:|
| `cardapio.md` | 5 |
| `tabela_precos.md` | 6 |
| `politicas.md` | 8 |
| `pedidos_anteriores.jsonl` | 8 |

São 27 trechos, todos com 768 posições. A segunda execução respondeu "sem mudanças" para os quatro arquivos e não chamou o Gemini.

Ainda não há métrica de qualidade: recall@k e MRR chegam no card #21. Só então dá para dizer se essas escolhas são boas.

## Experimento para Julia

**Objetivo:** ver o versionamento funcionando.

1. Em `data/confeitaria_ficticia/politicas.md`, mude o prazo de "5 dias" para "6 dias" na seção "Prazos mínimos".
2. Rode `python -m encomendas_os.indexacao`. Só `politicas.md` deve ser indexado de novo; os outros devem aparecer como "sem mudanças".
3. Volte o texto para "5 dias" e rode de novo. O que você espera ver? Confira em `.specs/features/indexacao/spec.md`, no requisito IDX-10.
4. Desfaça a mudança com `git checkout -- data/confeitaria_ficticia/politicas.md`.

**Pergunta para pensar:** se a seção "Prazos mínimos" tivesse 3 mil palavras, o que mudaria na divisão? Isso é o passo 3 do roteiro.
