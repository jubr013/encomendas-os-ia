# Indexação dos documentos: especificação

## Problema

O passo 1 do roteiro de RAG precisa dos documentos da confeitaria divididos em trechos, com um vetor por trecho, gravados no PostgreSQL. Sem isso, a busca do card #19 não tem o que consultar. A mecânica fica visível, sem framework.

## Objetivos

- [x] Gravar `cardapio.md`, `tabela_precos.md`, `politicas.md` e `pedidos_anteriores.jsonl` em `documentos` e `trechos`, com vetores de 768 posições.
- [x] Indexar de novo sem duplicar nada e sem gastar cota quando nada mudou.
- [x] Deixar a busca enxergar só a versão mais recente de cada arquivo.

## Fora de escopo

| Item | Motivo |
|---|---|
| Busca por similaridade | Card #19 |
| Tirar do índice um arquivo removido | A lista de arquivos é fixa nesta etapa |
| Comparar estratégias de divisão | Passo 3 do roteiro, depois da medição do card #21 |
| Converter os pedidos em texto corrido | Mesma razão: começa simples e só muda se a medição mostrar ganho |
| `README.md` e `conversas.jsonl` | O primeiro descreve a pasta; o segundo é conjunto de avaliação, não documento de consulta |
| Repetir chamadas depois de erro 429 ou 503 | O erro fica claro e a indexação pode ser rodada de novo |
| Trava entre execuções simultâneas | Projeto de uma pessoa, com execução manual |

## Suposições

| Decisão | Escolha | Motivo | Confirmada? |
|---|---|---|---|
| Tamanho do vetor | 768 | Decisão de Julia em 01/12/2026 | Sim |
| Divisão do Markdown | Um trecho por seção `##`, com o título da seção dentro do trecho | As seções já agrupam um assunto, e todas cabem com folga no limite de 8192 tokens | Sim, em 01/12/2026 |
| Divisão dos pedidos | Um trecho por linha do `.jsonl`, com o JSON como está | Começa simples; formatar fica para o passo 3 | Sim, em 01/12/2026 |
| Título no vetor | O título do documento vai no prefixo `title:` do `gemini-embedding-2` | Formato oficial; dá contexto a cada seção | Sim, em 01/12/2026 |
| Versão vigente | A de maior `id` em cada `origem`, exposta pela visão `trechos_vigentes` | `id` cresce a cada inserção; a busca consulta a visão | Sim, em 01/12/2026 |
| Volta a um conteúdo antigo | O documento antigo com o mesmo `hash` é apagado e gravado de novo, virando o vigente | Mantém a chave única de `origem` + `hash` sem mudar o esquema | Sim, em 01/12/2026 |
| Coluna `embedding` | `NOT NULL`; documento, trechos e vetores entram na mesma transação | Trecho sem vetor não serve para a busca | Sim, em 01/12/2026 |
| Testes de esquema | MIG-04 e MIG-11 passam a incluir `embedding` e a visão | O esquema muda de propósito; os testes acompanham a nova regra | Sim, em 01/12/2026 |
| Indexação real | Ao final, o comando roda no Neon com o Gemini real | É o que o card pede: os documentos gravados no banco | Sim, em 01/12/2026 |

**Perguntas abertas:** nenhuma; Julia confirmou as escolhas acima em 01/12/2026.

## Histórias

### P1: Esquema para vetores

1. **IDX-01:** QUANDO as migrações forem aplicadas, ENTÃO `trechos` DEVE ter a coluna `embedding` do tipo `vector(768)`, sem aceitar nulo.
2. **IDX-02:** QUANDO houver mais de um documento com a mesma `origem`, ENTÃO a visão `trechos_vigentes` DEVE devolver só os trechos do documento de maior `id` dessa origem, com as colunas `id`, `documento_id`, `origem`, `titulo`, `ordem`, `conteudo` e `embedding`.

### P1: Divisão em trechos

1. **IDX-03:** QUANDO um arquivo `.md` for dividido, ENTÃO cada seção iniciada por `## ` DEVE virar um trecho com a linha do título e o corpo, sem espaços nas pontas. O texto entre o título `# ` e a primeira seção DEVE virar um trecho, sem a linha `# `, se não ficar vazio; linhas antes do título também entram nesse trecho. Só a primeira linha `# ` sai; outra linha `# ` fica na seção em que aparece. Seções só com o título, sem corpo, DEVEM ser ignoradas. Linhas `### ` ficam dentro da seção em que aparecem. A `ordem` DEVE começar em 0, na ordem do arquivo.
2. **IDX-04:** QUANDO um arquivo `.jsonl` for dividido, ENTÃO cada linha não vazia DEVE virar um trecho com o texto da linha, sem espaços nas pontas.
3. **IDX-05:** QUANDO um documento for lido, ENTÃO o `titulo` DEVE ser o texto da primeira linha `# `, sem o `# `; sem essa linha, DEVE ser o nome do arquivo.
4. **IDX-06:** QUANDO um documento for lido, ENTÃO as quebras `\r\n` DEVEM virar `\n`, e o `hash` DEVE ser o SHA-256 em hexadecimal desse texto em UTF-8.

### P1: Gravação

1. **IDX-07:** QUANDO um arquivo for indexado pela primeira vez, ENTÃO DEVE ser gravado um documento com `origem` igual ao nome do arquivo, o `titulo`, o texto normalizado em `conteudo` e o `hash`, mais um trecho por divisão com o vetor correspondente. Os vetores DEVEM vir de uma única chamada ao provedor por documento, com uso `documento`, dimensão 768 e o `titulo`.
2. **IDX-08:** QUANDO um arquivo for indexado de novo sem mudanças, ENTÃO nada DEVE ser gravado, o provedor não DEVE ser chamado, e o resultado DEVE indicar "sem mudanças".
3. **IDX-09:** QUANDO o conteúdo de um arquivo mudar, ENTÃO DEVE ser gravado um novo documento com seus trechos, o anterior DEVE ser mantido, e `trechos_vigentes` DEVE devolver só os trechos novos dessa origem.
4. **IDX-10:** QUANDO um arquivo voltar a um conteúdo que já foi indexado e não é o vigente, ENTÃO o documento antigo com esse `hash` DEVE ser apagado com seus trechos e gravado de novo, passando a ser o vigente.
5. **IDX-11:** QUANDO o provedor falhar em um arquivo, ENTÃO nada desse arquivo DEVE ser gravado, o erro DEVE citar o nome do arquivo, e os arquivos já indexados na mesma execução DEVEM permanecer gravados.

### P1: Provedor com título

1. **IDX-12:** QUANDO um documento tiver título, ENTÃO o texto enviado ao `gemini-embedding-2` DEVE ser `title: {titulo} | text: {trecho}`; sem título, DEVE continuar `title: none | text: {trecho}`.

### P1: Comando

1. **IDX-13:** QUANDO `python -m encomendas_os.indexacao` rodar, ENTÃO DEVE indexar os quatro arquivos com a conexão pooled e imprimir uma linha por arquivo: `{arquivo}: {n} trechos indexados` ou `{arquivo}: sem mudanças`, sem imprimir URL nem chave.

## Casos de borda

- QUANDO um arquivo tiver `\r\n`, ENTÃO o `hash` DEVE ser igual ao do mesmo texto com `\n` (IDX-06).
- QUANDO o provedor devolver menos vetores que trechos, ENTÃO nada do arquivo DEVE ser gravado (IDX-11, com o erro do card #17).

## Dimensões implícitas

- **Repetição segura:** IDX-08 e IDX-10.
- **Falha parcial:** IDX-11.
- **Dependência externa:** os erros do Gemini já são claros pelo card #17; repetir chamadas está fora de escopo.
- **Ciclo de vida dos dados:** versões antigas são mantidas (IDX-09), exceto a recriada em IDX-10.
- **Concorrência:** não se aplica, conforme a tabela de fora de escopo.
- **Demais dimensões:** não se aplicam a este escopo.

## Rastreabilidade

| Requisito | Tarefa | Status |
|---|---|---|
| IDX-01, IDX-02 | T1 | Verificado |
| IDX-12 | T2 | Verificado |
| IDX-03 a IDX-06 | T3 | Verificado |
| IDX-07 a IDX-11 | T4 | Verificado |
| IDX-13 | T5 | Verificado |

**Cobertura:** 13 requisitos, 13 mapeados, nenhum sem tarefa.
