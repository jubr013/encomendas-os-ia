# Métricas da busca: especificação

## Problema

Com o gabarito do card #20, dá para medir a busca do card #19. O passo 2 do roteiro de RAG pede os valores de referência antes de qualquer otimização, para que cada mudança futura seja comparada com eles.

## Objetivos

- [x] Um comando mede recall@k e MRR sobre o gabarito e grava um relatório versionado.
- [x] O relatório registra o modelo e os parâmetros, para comparar medições futuras.

## Fora de escopo

| Item | Motivo |
|---|---|
| Otimizar a busca | Passos 3 a 5 do roteiro, depois desta medição |
| Métricas de resposta gerada | Passo 6 |
| Repetir chamada depois de erro do Gemini | Mesma decisão dos cards anteriores |

## Suposições

| Decisão | Escolha | Motivo | Confirmada? |
|---|---|---|---|
| Valores de `k` | 1, 3 e 5 | 5 é o padrão da busca; 1 mostra se o primeiro resultado já acerta | Não |
| Limite do MRR | Só os 5 primeiros resultados contam; sem acerto até lá, a pergunta vale 0 | Igual ao maior `k` medido, e é o que o comando mostra | Não |
| Acerto | Resultado com a mesma `origem` e com o texto `contem` de um item de `relevantes` | Segue o formato estável do gabarito | Sim |
| Relatório | `docs/avaliacoes/busca.md`, sobrescrito a cada medição; o histórico fica no Git | Um arquivo legível, com versões comparáveis pelo diff | Não |

**Perguntas abertas:** nenhuma.

## Histórias

### P1: Cálculo

1. **MET-01:** QUANDO uma pergunta tiver `n` respostas relevantes e `a` delas aparecerem entre os `k` primeiros resultados, ENTÃO o recall@k dela DEVE ser `a / n`, contando cada resposta relevante uma vez só.
2. **MET-02:** QUANDO o primeiro resultado relevante estiver na posição `p` (contando de 1), ENTÃO a recíproca dela DEVE ser `1 / p`; sem acerto nos 5 primeiros, DEVE ser 0. O MRR DEVE ser a média das recíprocas.
3. **MET-03:** QUANDO o gabarito for medido, ENTÃO o sistema DEVE buscar cada pergunta uma vez com `k = 5` e devolver a média de recall@1, recall@3, recall@5 e MRR, no geral e por `tipo`, mais a posição do primeiro acerto de cada pergunta.

### P1: Relatório e comando

1. **MET-04:** QUANDO o relatório for gerado, ENTÃO DEVE registrar a data, o modelo de embeddings, a dimensão, a regra de divisão, o número de perguntas, as médias gerais e por tipo com 3 casas decimais, e uma linha por pergunta com a posição do primeiro acerto ou `nenhum`.
2. **MET-05:** QUANDO `python -m encomendas_os.avaliacao` rodar, ENTÃO DEVE usar a conexão pooled, gravar o relatório em `docs/avaliacoes/busca.md` e imprimir as médias gerais.

## Rastreabilidade

| Requisito | Tarefa | Status |
|---|---|---|
| MET-01 a MET-05 | T1: `src/encomendas_os/avaliacao.py` e `tests/test_avaliacao.py` | Verificado; ver `.specs/features/busca/validation.md`. Primeira medição em `docs/avaliacoes/busca.md` |

**Cobertura:** 5 requisitos, 5 mapeados.
