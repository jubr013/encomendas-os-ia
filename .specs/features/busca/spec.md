# Busca por similaridade: especificação

## Problema

Com os trechos indexados no card #18, falta a outra metade do passo 1 do RAG: dada uma pergunta, encontrar os trechos de sentido mais próximo. Sem isso, não há o que medir no card #21.

## Objetivos

- [x] Um comando recebe uma pergunta e mostra os `k` trechos mais próximos, com origem e distância.
- [x] A busca considera só a versão vigente de cada arquivo.

## Fora de escopo

| Item | Motivo |
|---|---|
| Índice HNSW ou IVFFlat | Com 27 trechos, a busca exata é instantânea; índice só faz sentido com muito mais dados |
| Busca textual e híbrida | Passo 4 do roteiro |
| Reranking | Passo 5 do roteiro |
| Gerar resposta com o modelo de texto | Passo 6 do roteiro |
| Repetir chamada depois de erro do Gemini | Mesma decisão do card #18 |

## Suposições

| Decisão | Escolha | Motivo | Confirmada? |
|---|---|---|---|
| Medida de distância | Distância de cosseno (`<=>` do pgvector) | Os vetores vêm normalizados, e o cosseno compara só a direção, que é o que carrega o sentido | Não |
| `k` padrão | 5 | Com 27 trechos, 5 mostra as melhores opções sem poluir; o card #21 mede k = 1, 3 e 5 | Não |
| Vetor da pergunta | Uso `consulta`, dimensão 768 | Formato oficial do `gemini-embedding-2` para buscas; tem de bater com os trechos | Sim |
| Saída do comando | Uma linha de cabeçalho por resultado, seguida do trecho com recuo | Legível no terminal e fácil de comparar | Não |

**Perguntas abertas:** nenhuma.

## Histórias

### P1: Busca

1. **BUS-01:** QUANDO uma pergunta for buscada, ENTÃO o sistema DEVE devolver até `k` trechos de `trechos_vigentes`, cada um com `origem`, `ordem`, `conteudo` e a distância de cosseno até a pergunta, em ordem crescente de distância.
2. **BUS-02:** QUANDO uma pergunta for buscada, ENTÃO o vetor dela DEVE vir de uma única chamada ao provedor, com uso `consulta`, dimensão 768 e sem título.
3. **BUS-03:** QUANDO `k` não for informado, ENTÃO o sistema DEVE usar 5. QUANDO `k` for menor que 1, ENTÃO DEVE lançar `ValueError` com a mensagem `k deve ser pelo menos 1.`, sem chamar o provedor.
4. **BUS-04:** QUANDO a pergunta estiver vazia ou só com espaços, ENTÃO o sistema DEVE lançar `ValueError` com a mensagem `Escreva uma pergunta.`, sem chamar o provedor.
5. **BUS-05:** QUANDO houver mais de uma versão de um arquivo, ENTÃO só os trechos da versão vigente DEVEM aparecer.

### P1: Comando

1. **BUS-06:** QUANDO `python -m encomendas_os.busca "pergunta" [--k N]` rodar, ENTÃO DEVE usar a conexão pooled e imprimir, para cada resultado, a linha `{posição}. {origem}, trecho {ordem} (distância {distância com 4 casas e ponto decimal})` seguida das linhas do trecho com recuo de 3 espaços.
2. **BUS-07:** QUANDO não houver trechos indexados, ENTÃO o comando DEVE imprimir `Nenhum trecho indexado. Rode python -m encomendas_os.indexacao.` e terminar com código 1.
3. **BUS-08:** QUANDO a pergunta estiver vazia ou `k` for menor que 1, ENTÃO o comando DEVE imprimir a mensagem de BUS-03 ou BUS-04 na saída de erro e terminar com código 2, sem abrir a conexão nem chamar o provedor.

## Casos de borda

- QUANDO `k` for maior que o número de trechos, ENTÃO DEVEM vir todos os trechos vigentes (BUS-01).

## Dimensões implícitas

- **Validação de entrada:** BUS-03 e BUS-04.
- **Dependência externa:** erros do Gemini já são claros pelo card #17.
- **Demais dimensões:** não se aplicam; a busca só lê.

## Rastreabilidade

| Requisito | Tarefa | Status |
|---|---|---|
| BUS-01 a BUS-08 | T1: busca e comando em `src/encomendas_os/busca.py`, testes em `tests/test_busca.py` | Verificado; ver `validation.md` |

**Cobertura:** 8 requisitos, 8 mapeados.
