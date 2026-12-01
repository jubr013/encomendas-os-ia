# Conjunto de referência da busca: especificação

## Problema

Antes de otimizar a busca, é preciso saber o quanto ela acerta. Para isso, o passo 2 do roteiro de RAG precisa de perguntas com as respostas corretas marcadas. Sem esse gabarito, qualquer mudança na indexação vira opinião.

## Objetivos

- [x] Ter um gabarito de perguntas que cubra os quatro arquivos indexados, com perguntas fáceis e difíceis.
- [x] Marcar as respostas de um jeito que continue válido se a divisão em trechos mudar.

## Fora de escopo

| Item | Motivo |
|---|---|
| Calcular métricas | Card #21 |
| Perguntas sem resposta nos documentos | Exigem decidir quando o sistema deve dizer que não sabe, o que é do passo 6 |
| Perguntas tiradas de `conversas.jsonl` | Aquele arquivo avalia a extração de pedidos, não a busca |

## Suposições

| Decisão | Escolha | Motivo | Confirmada? |
|---|---|---|---|
| Quem escreve | Claude rascunha, Julia revisa antes da medição | Decisão de Julia em 01/12/2026 | Sim |
| Onde fica | `data/confeitaria_ficticia/referencia_busca.jsonl` | Junto dos dados fictícios, e o teste de dados pessoais já cobre a pasta inteira | Sim, na revisão de 01/12/2026 |
| Como marcar a resposta | `origem` do arquivo mais um trecho de texto (`contem`) que identifica a parte certa | Não depende de `id` nem de `ordem`, que mudam se a divisão mudar | Sim, na revisão de 01/12/2026 |
| Tamanho | 24 perguntas | Cobre os quatro arquivos e os três tipos difíceis, e cabe na revisão de Julia | Sim, na revisão de 01/12/2026 |

**Perguntas abertas:** nenhuma.

## Histórias

### P1: Gabarito

1. **REF-01:** QUANDO o arquivo for lido, ENTÃO cada linha DEVE ser um JSON com `id` único, `pergunta` única e não vazia, `tipo` entre `direta`, `sinonimo`, `valor_exato` e `erro_digitacao`, e `relevantes` como lista não vazia de objetos com `origem` e `contem`. Os tipos significam: `direta` usa as palavras do documento; `sinonimo` usa outras palavras para a mesma coisa; `valor_exato` pede ou cita um preço, uma quantidade ou um código; `erro_digitacao` tem erros, falta de acento ou abreviações. Quando mais de uma parte responde à pergunta, todas entram em `relevantes`.
2. **REF-02:** QUANDO as perguntas forem contadas, ENTÃO os `relevantes` DEVEM apontar para os quatro arquivos indexados, e cada tipo difícil (`sinonimo`, `valor_exato` e `erro_digitacao`) DEVE ter pelo menos 3 perguntas.
3. **REF-03:** QUANDO a divisão atual em trechos for aplicada, ENTÃO cada `contem` DEVE aparecer em exatamente um trecho do arquivo indicado em `origem`.
4. **REF-04:** QUANDO o arquivo for conferido, ENTÃO ele NÃO DEVE conter dados pessoais; o teste de dados pessoais da pasta já cobre isso.

## Rastreabilidade

| Requisito | Tarefa | Status |
|---|---|---|
| REF-01 a REF-04 | T1: `referencia_busca.jsonl` e `tests/test_referencia_busca.py` | Verificado; ver `.specs/features/busca/validation.md` |

**Cobertura:** 4 requisitos, 4 mapeados.
