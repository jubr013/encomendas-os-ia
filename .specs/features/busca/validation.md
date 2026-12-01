# Busca, conjunto de referência e métricas: validação

**Data:** 2026-12-01
**Specs:** `.specs/features/busca/spec.md`, `.specs/features/referencia-busca/spec.md` e `.specs/features/metricas-busca/spec.md`
**Faixa:** `c1ce792..3eb0a8d`, na branch `feat/21-recall-mrr` (worktree `05Encomendas_OS_IA-wt19`)
**Verificador:** subagente independente; não escreveu este código.

**Resultado:**

| Feature | Card | Resultado |
|---|---|---|
| Busca por similaridade | #19 | **PASS, com ressalvas.** 7 de 7 requisitos com citação. 4 das 9 mutações não foram medidas, porque os testes que as pegariam precisam de banco. |
| Conjunto de referência | #20 | **PASS, com ressalvas de conteúdo.** 4 de 4 requisitos com citação, e as 5 mutações de dados morreram. Algumas perguntas pedem a revisão de Julia (gaps 2 e 3). |
| Métricas da busca | #21 | **FAIL, por uma lacuna menor.** 5 de 5 requisitos com citação, mas a mutação no caminho do relatório sobreviveu: nenhum teste confere `docs/avaliacoes/busca.md` (gap 1). |

---

## Regras desta rodada

- **Banco:** nenhuma conexão. A worktree não tem `.env`, e nenhuma pasta acima dela tem (conferi só a existência). Além disso, o dicionário de ambiente do `subprocess` tirou toda variável com `DATABASE` no nome. Os testes de banco foram pulados.
- **Gemini:** a API real não foi chamada. `GEMINI_API_KEY` foi passada vazia pelo dicionário de ambiente do `subprocess`, e os 2 testes reais foram pulados.
- **Comandos proibidos:** não rodei `python -m encomendas_os.busca`, `.indexacao`, `.avaliacao` nem `.migracoes`.
- **Pasta principal:** não foi lida nem tocada. O `.env` dela não foi lido.
- **Origem do código:** o projeto está instalado em modo editável apontando para a pasta principal. Por isso, todo pytest rodou com `PYTHONPATH` no `src` da worktree, ou da cópia temporária. `encomendas_os.__file__`, `busca.__file__` e `avaliacao.__file__` vieram da worktree no build e da cópia no sensor.
- **Tempo:** todo `subprocess.run` teve limite de 240 s. Nenhum estourou.
- **Segredos:** a saída passou por filtro de `postgres://`, `postgresql://` e `AIza...`. O diff não tem URL nem chave.
- **Árvore real:** `git status` limpo antes e depois. Este relatório é o único arquivo novo, sem commit.
- **Fora do diff de propósito:** `docs/avaliacoes/busca.md` e a nota de aprendizado do card #21 ainda não existem. Eles esperam a revisão de Julia sobre as perguntas. Registro aqui e não os criei.

---

## Conclusão das tarefas

| Tarefa | Status | Notas |
|---|---|---|
| Busca T1 | Feita | `busca/spec.md:62` diz "Implementado". Commit `84a2b02`. |
| Referência T1 | Feita | `referencia-busca/spec.md:44` diz "Implementado". Commit `6be7448`. |
| Métricas T1 | Feita, com status desatualizado | `metricas-busca/spec.md:48` ainda diz "Pendente", mas o commit `3eb0a8d` tem código e testes. A medição real não foi feita, de propósito. |

Não há `tasks.md` nas três features. As specs trazem a tarefa única na tabela de rastreabilidade.

---

## Busca (#19)

Arquivo: `tests/test_busca.py` (abreviado `tb`). Os testes marcados com **[banco]** foram pulados nesta rodada.

| Critério | Resultado definido na spec | `arquivo:linha` e asserção | Resultado |
|---|---|---|---|
| BUS-01 | Até `k` trechos de `trechos_vigentes`, com `origem`, `ordem`, `conteudo` e distância de cosseno, em ordem crescente | `tb:65`: `[(r.origem, r.ordem, r.conteudo) ...] == [("politicas.md", 1, "igual"), ("politicas.md", 2, "perto")]`, com `k=2` sobre 3 trechos; `tb:70-71`: distâncias `0.0` e `0.4` com `math.isclose` **[banco]** | PASS, não executado aqui. A asserção é exata e mataria S1 e S2. |
| BUS-02 | Uma chamada, uso `consulta`, dimensão 768, sem título | `tb:72`: `provedor.chamadas == [{"textos": ["qual o prazo?"], "uso": "consulta", "dimensao": 768, "titulo": None}]` **[banco]** | **PASS com ressalva.** A asserção é exata, mas só existe num teste de banco. Sem banco, S3 sobrevive (gap 4). |
| BUS-03 | Sem `k`, usa 5; `k < 1` lança `ValueError("k deve ser pelo menos 1.")` sem chamar o provedor | `tb:81`: `len(busca.buscar(...)) == 5` com 6 trechos **[banco]**; `tb:109`, `:117`: `pytest.raises(ValueError, match="k deve ser pelo menos 1.")` com `k=0`; `tb:120`: `provedor.chamadas == []`; `tb:169`: o comando pede `("bolo", 5)` | PASS. `match` é busca por regex, não igualdade (gap 9). |
| BUS-04 | Pergunta vazia ou só com espaços lança `ValueError("Escreva uma pergunta.")` sem chamar o provedor | `tb:110-111`: `""` e `"   "`; `tb:117`: `match=mensagem`; `tb:120`: `provedor.chamadas == []` | PASS |
| BUS-05 | Só trechos da versão vigente | `tb:98`: `[r.conteudo for r in resultados] == ["prazo novo"]`, com a versão antiga mais próxima da pergunta **[banco]** | PASS, não executado aqui. O desenho é bom: a versão antiga ganharia na distância. |
| BUS-06 | Conexão pooled; linha `{posição}. {origem}, trecho {ordem} (distância {4 casas})` e trecho com recuo de 3 espaços | `tb:154`: `comando.conexoes == [False]`; `tb:155`: `[("qual o prazo?", 2)]`; `tb:156-163`: saída exata, com `0.1235`, `0.5000` e linha vazia recuada | PASS. O separador decimal não está na spec (gap 8). |
| BUS-07 | Sem trechos, imprime `Nenhum trecho indexado. Rode python -m encomendas_os.indexacao.` e sai com 1 | `tb:173`: `busca.main(["bolo"]) == 1`; `tb:174-176`: saída exata | PASS. O `sys.exit(main())` de `busca.py:71` não é exercitado; risco baixo. |

**Caso de borda:** `k` maior que o total devolve todos. `tb:88`: `len(...) == 2` com `k=10` **[banco]**. PASS, não executado aqui.

**Status:** 7 de 7 com citação. 6 PASS e 1 PASS com ressalva. 5 dos 11 testes novos precisam de banco.

---

## Conjunto de referência (#20)

Arquivo: `tests/test_referencia_busca.py` (abreviado `tr`).

| Critério | Resultado definido na spec | `arquivo:linha` e asserção | Resultado |
|---|---|---|---|
| REF-01 | Cada linha é JSON com `id` único, `pergunta` única e não vazia, `tipo` entre os 4, `relevantes` não vazia de objetos com `origem` e `contem` | `tr:10`: `json.loads` em cada linha; `tr:19`: `set(item) == {"id", "pergunta", "tipo", "relevantes"}`; `tr:20`: `item["pergunta"].strip()`; `tr:21`: `item["tipo"] in TIPOS`; `tr:22-23`: lista não vazia e `set(relevante) == {"origem", "contem"}`; `tr:29`: `len(valores) == len(set(valores))` para `id` e `pergunta` | PASS. O teste não confere se os valores são texto; risco baixo. |
| REF-02 | Os 4 arquivos indexados aparecem; cada tipo difícil tem 3 ou mais perguntas | `tr:34`: `origens == set(indexacao.ARQUIVOS)`; `tr:39`: `tipos[tipo] >= 3` para os 3 tipos | PASS. A contagem atual é 7 `direta`, 7 `sinonimo`, 5 `valor_exato` e 5 `erro_digitacao`, total 24. |
| REF-03 | Cada `contem` aparece em exatamente um trecho do arquivo de `origem` | `tr:49`: `sum(relevante["contem"] in trecho for trecho in trechos) == 1`, com os trechos de `indexacao.ler_documento` (`tr:11-14`) | PASS. 25 parâmetros, um por resposta. |
| REF-04 | Sem dados pessoais | `tests/test_dados_ficticios.py:77-80`: percorre `PASTA.iterdir()` com e-mail, telefone e CPF | PASS. O arquivo novo entra sozinho: a coleta do teste subiu 3 casos (um por tipo de dado). |

**Status:** 4 de 4 com citação, todos PASS.

### Conteúdo do gabarito

Li as 24 perguntas e as seções apontadas nos 4 arquivos.

| Id | `contem` identifica a seção certa? | A seção responde? | Observação |
|---|---|---|---|
| R01 | Sim, `cardapio.md` "## Bolos" | Sim | `tabela_precos.md` "## Bolos" também lista os 4 sabores e não está em `relevantes` (gap 3). |
| R02 | Sim, linha `BOL-RED` | Sim, 130,00 por kg | - |
| R03 | Sim, "## Prazos mínimos" | Sim, 5 dias | - |
| R04 | Sim, "## Funcionamento" | Sim, por dedução: terça a sábado | - |
| R05 | Sim, "## Sinal e pagamento" | Sim | Mesma seção de R09, o que é aceitável. |
| R06 | Sim, `cardapio.md` "## Individuais" | Sim | `tabela_precos.md` "## Individuais" (`POT-NIN`) também responde (gap 3). |
| R07 | Sim, `P004` | Sim, jantar de noivado | - |
| R08 | Sim, `cardapio.md` "## Doces de festa" | Sim | `tabela_precos.md` "## Doces de festa" também responde (gap 3). Como `sinonimo` é fraco: "docinho" e "festa" estão no texto (gap 5). |
| R09 | Sim | Sim, sinal de 50% | - |
| R10 | Sim, "## Cancelamento" | Sim | - |
| R11 | Sim, "## Temas e personagens" | Sim, a resposta é "não reproduzimos" | - |
| R12 | Sim, `cardapio.md` "## Bolos" | Sim, "Precisa de refrigeração" | - |
| R13 | Sim, `P005` | **Não exatamente.** `P005` é chá de bebê, e a pergunta fala de chá revelação, que é outro evento | Gap 2. |
| R14 | Sim, `P008` | Sim, "mini wedding" | "Mesa de doces" é literal; o sinônimo é só casamento e wedding. |
| R15 | Sim, `DOC-CAM` | Sim, 2,60 | - |
| R16 | Sim, `ENT-Z2` | Sim, 25,00 | - |
| R17 | Sim, "## Pedido mínimo" | Sim, 1,5 kg | Pergunta pede um valor, não cita um (gap 5). |
| R18 | Sim, `P002` | Sim, total 665,00 | - |
| R19 | Sim, `ADD-TOP` | Sim, 25,00 | Pergunta pede um valor, não cita um (gap 5). |
| R20 | Sim, `CUP-BAU` | Sim, 12,00 | - |
| R21 | Sim, "## Entrega" | Sim, Zona 1 | - |
| R22 | Sim, "## Descontos" | Sim | - |
| R23 | Sim, `P007` | Sim, tema safári | - |
| R24 | Sim, as duas | Sim, 50 unidades nas duas | Única pergunta com 2 respostas; testa bem o recall. |

**Observação:** os `contem` de pedidos (`"id": "P004"`) dependem do espaço depois dos dois-pontos no `.jsonl`. Se o arquivo for regravado sem esse espaço, REF-03 falha e avisa. Não é defeito.

---

## Métricas da busca (#21)

Arquivo: `tests/test_avaliacao.py` (abreviado `ta`).

| Critério | Resultado definido na spec | `arquivo:linha` e asserção | Resultado |
|---|---|---|---|
| MET-01 | recall@k = `a / n`, cada resposta contada uma vez | `ta:13-18` com `ta:22`: `recall_em_k(acertos, total, k) == esperado`, com `0.0`, `0.5`, `1.0`, duplicata `([0, 0, None], 2, 3) -> 0.5` e `([0], 1, 1) -> 1.0` | PASS |
| MET-02 | Recíproca `1 / p`; 0 sem acerto nos 5 primeiros; MRR é a média | `ta:28-32` com `ta:36`: `1.0`, `1/3`, `0.0` e acerto na 6ª posição dando `0.0`; `ta:100-101`: MRR geral `0.75` | PASS |
| MET-03 | Cada pergunta buscada uma vez com `k = 5`; médias de recall@1, @3, @5 e MRR, no geral e por tipo; posição do primeiro acerto | `ta:97`: `chamadas == [("prazo?", 5), ("docinho?", 5)]`; `ta:98`: `{"R01": 1, "R02": 2}`; `ta:100-105`: médias de `Geral` e `sinonimo`; `ta:106`: `list(medicao.medias) == ["Geral", "direta", "sinonimo"]`; `ta:114`: `{"R01": None}` | PASS. As médias de `direta` aparecem só no relatório (`ta:131`). |
| MET-04 | Data, modelo, dimensão, divisão, número de perguntas, médias com 3 casas, linha por pergunta com posição ou `nenhum` | `ta:124-129`: as 5 linhas de cabeçalho exatas; `ta:130-132`: `"| Geral | 2 | 0.500 | 0.750 | 1.000 | 0.750 |\n"` e os grupos; `ta:133-134`: linhas por pergunta; `ta:143`: `"| R01 | direta | prazo? | nenhum |\n"` | PASS. O texto da divisão está fixo em `avaliacao.py:89`, sem ligação com `indexacao.py` (gap 10). |
| MET-05 | Conexão pooled, grava em `docs/avaliacoes/busca.md`, imprime as médias gerais | `ta:168`: `conexoes == [False]`; `ta:171-173`: o arquivo gravado é igual a `gerar_relatorio(...)`; `ta:174-177`: saída exata | **GAP parcial.** O teste passa `saida=tmp_path / "busca.md"` (`ta:164-166`), e nenhum teste confere o padrão `RELATORIO` de `avaliacao.py:15`. A mutação S20 sobreviveu (gap 1). |

**Status:** 5 de 5 com citação. 4 PASS e 1 com gap parcial.

**Relatório real:** `docs/avaliacoes/busca.md` não existe, de propósito. A medição espera a revisão das perguntas por Julia.

---

## Sensor de discriminação

**Profundidade:** expandida, com 21 mutações de código e 6 de dados.

**Controles:** cópia temporária dos arquivos de `git ls-files` da worktree, dentro do scratchpad, com `PYTHONPATH` no `src` da cópia. `encomendas_os.__file__` e `busca.__file__` vieram da cópia. Sem mutação, os 3 arquivos de teste deram 74 aprovados e 5 pulados, antes e depois das mutações. As 3 cópias usadas foram apagadas ao final.

**Modo:** cada mutação rodou só o arquivo de teste do módulo mutado, em sequência.

| ID | Local | Mutação | Testes | Resultado |
|---|---|---|---|---|
| S1 | `busca.py:38` | `ORDER BY 4 DESC` | `tb` | Não medido sem banco (sobreviveu) |
| S2 | `busca.py:41` | `LIMIT` recebe `None`, ou seja, sem limite | `tb` | Não medido sem banco (sobreviveu) |
| S3 | `busca.py:31` | Uso `documento` em vez de `consulta` | `tb` | Não medido sem banco (sobreviveu). Só `tb:72`, de banco, pega. |
| S4 | `busca.py:29` | Sem a checagem de `k < 1` | `tb` | Morta (1) |
| S5 | `busca.py:27` | Sem a checagem de pergunta vazia | `tb` | Morta (2) |
| S6 | `busca.py:37` | Lê `trechos` em vez de `trechos_vigentes` | `tb` | Não medido sem banco (sobreviveu) |
| S7 | `busca.py:55` | Comando usa a conexão direta | `tb` | Morta (1) |
| S8 | `busca.py:59` | Comando devolve 0 sem trechos | `tb` | Morta (1) |
| S9 | `busca.py:63` | Distância com 2 casas | `tb` | Morta (1) |
| S21 | `busca.py:13` | `K_PADRAO = 3` | `tb` | Morta (1) |
| S10 | `avaliacao.py:46` | Recall conta duplicatas (lista em vez de conjunto) | `ta` | Morta (1) |
| S11 | `avaliacao.py:47` | Recall divide por `k` | `ta` | Morta (5) |
| S12 | `avaliacao.py:51` | Recíproca sem o limite de 5 | `ta` | Morta (1) |
| S13 | `avaliacao.py:38` | `marcar_acertos` ignora a `origem` | `ta` | Morta (1) |
| S14 | `avaliacao.py:63` | `medir` busca com `k = 3` | `ta` | Morta (1) |
| S15 | `avaliacao.py:70` | Agrupa por `id` em vez de `tipo` | `ta` | Morta (2) |
| S19 | `avaliacao.py:76` | Contagem por grupo usa o total geral | `ta` | Morta (2) |
| S16 | `avaliacao.py:99` | Relatório com 2 casas | `ta` | Morta (1) |
| S17 | `avaliacao.py:110` | Relatório sem `nenhum` | `ta` | Morta (1) |
| S18 | `avaliacao.py:119` | Comando usa a conexão direta | `ta` | Morta (1) |
| S20 | `avaliacao.py:15` | Relatório padrão vai para `outro.md` | `ta` | **Sobreviveu** (gap 1) |
| D1 | `referencia_busca.jsonl:1` | `contem` de R01 vira `Bolo`, que aparece em vários trechos | `tr` | Morta (1) |
| D1r | D1 mais `tr:49` relaxado para `>= 1` | Teste de "exatamente um" afrouxado | `tr` | Sobreviveu, como esperado. Mostra que o `== 1` é o que pega D1. |
| D2 | `referencia_busca.jsonl:2` | `contem` inexistente (`BOL-ROSA`) | `tr` | Morta (1) |
| D3 | `referencia_busca.jsonl:19` | `tipo` inválido | `tr` | Morta (1) |
| D4 | `referencia_busca.jsonl:15-17` | `valor_exato` cai para 2 perguntas | `tr` | Morta (1) |
| D5 | `referencia_busca.jsonl:2` | Pergunta duplicada | `tr` | Morta (1) |

**Resultado:** das 26 mutações que deveriam morrer, 21 morreram, 4 não foram medidas sem banco e 1 sobreviveu (S20). D1r é um controle: tinha de sobreviver.

**Observações:**

- **S1, S2, S3 e S6** caem em testes de banco bem escritos (`tb:65-74`, `tb:81`, `tb:98`). Pela leitura, cada um mataria a mutação correspondente. Isso não foi medido nesta rodada. Pelo motivo de pulo de `tests/test_banco.py:83`, o CI tem um PostgreSQL, então esses testes devem rodar lá.
- **S3** é o único dos quatro que poderia ser pego sem banco: o dublê do provedor recebe a chamada antes da consulta SQL (gap 4).
- Na primeira rodada, D1 e D3 não foram aplicadas porque o texto buscado aparecia mais de uma vez. O script recusa nesses casos. Na segunda rodada, com textos únicos, foram aplicadas e medidas.

---

## Qualidade do código

| Princípio | Status |
|---|---|
| Código mínimo | OK. `busca.py` tem 71 linhas e `avaliacao.py` tem 132, sem abstração sobrando. |
| Mudanças cirúrgicas | OK. Os 12 arquivos do diff batem com os 3 cards. Nenhum arquivo antigo de código mudou. |
| Sem escopo extra | OK. A linha `MRR: conta só os 5 primeiros` no relatório (`avaliacao.py:91`) vai além da spec, mas documenta uma suposição dela. |
| Segue os padrões do repositório | OK. O comando segue o modelo de `indexacao.py`, com `banco.conectar()` e dublês por `monkeypatch`. |
| Valores asseridos batem com a spec | OK, com a ressalva de MET-05. |
| Cobertura por camada | Ressalva: BUS-01, BUS-02, BUS-05 e o caso de borda só têm teste de banco. |
| Todo teste liga a um requisito | OK. `ta:39-51` liga à suposição de acerto de `metricas-busca/spec.md:29`. |
| Orientações seguidas: `CLAUDE.md`, `pyproject.toml` | OK. Sem URL, senha ou chave no diff. `ruff` passa. |

**Observações, sem bloqueio:**

- **Entrada inválida no comando de busca:** `main()` abre a conexão (`busca.py:55`) antes de `buscar` validar a pergunta e o `k`. O `ValueError` sai como traceback. A spec não diz como o comando trata isso (gap 7).
- **`docs/aprendizados/02-busca.md:34-37`** mostra distâncias com vírgula, e o comando imprime com ponto. A nota é texto para Julia, então não é erro, mas vale alinhar com a decisão do gap 8.
- **`docs/aprendizados/02-busca.md:23`** cita o prefixo `task: search result | query: ...`. Confere com `provedores.py:45-46`.
- **27 trechos**, citado na spec e na nota, confere com a divisão atual: 5 do cardápio, 6 da tabela, 8 das políticas e 8 pedidos.

---

## Verificação de build

- **Comando:** `ruff check . --no-cache` e `pytest -p no:cacheprovider -q --tb=short -rs`, na worktree, com `CI=true`, `GEMINI_API_KEY=""` e `PYTHONPATH` no `src` da worktree, passados pelo dicionário de ambiente do `subprocess`.
- **ruff:** saída 0. `All checks passed!`
- **pytest:** saída 0. 161 aprovados, 0 falhas, 44 pulados, em 6,7 s.
- **Pulados, todos esperados:**
  - 41 testes de banco (`test_banco.py:90`, `test_busca.py:53`, `:77`, `:84`, `:91`, `:101`, `test_indexacao.py` com 6, `test_migracoes.py` com 28): sem `DATABASE_URL`, porque a worktree não tem `.env`.
  - `tests/test_banco.py:83`: o pooler do Neon não existe fora do Neon.
  - `tests/test_provedores.py:159` e `:164`: testes reais do Gemini, sem chave.
- **Testes antes da faixa:** 123 (coletados em `c1ce792`, numa extração temporária já apagada).
- **Testes depois:** 205 (161 aprovados e 44 pulados).
- **Diferença:** +82. São 11 em `tb`, 15 em `ta`, 53 em `tr` e 3 novos casos de dados pessoais em `test_dados_ficticios.py`, pelo arquivo novo da pasta. Nenhum teste foi removido nem afrouxado.

**Não verificado nesta rodada:**

- Os 5 testes de banco de `tb` e as mutações S1, S2, S3 e S6, por falta de banco na worktree.
- A busca real no Neon e as distâncias de `docs/aprendizados/02-busca.md:34-37`, por regra.
- A chamada real ao `gemini-embedding-2` com o prefixo de consulta.
- O comando `python -m encomendas_os.avaliacao`, o relatório real e os valores de recall e MRR. Eles esperam a revisão de Julia.
- O CI real no GitHub e o build no Linux.

---

## Planos de correção

Nada foi corrigido.

| # | Gravidade | Lacuna | Evidência | Correção proposta |
|---|---|---|---|---|
| 1 | Menor, bloqueia o PASS do #21 | MET-05 exige gravar em `docs/avaliacoes/busca.md`, mas nenhum teste confere o caminho padrão. S20 sobreviveu | `avaliacao.py:15`; `ta:164-166` | Afirmar `avaliacao.RELATORIO == Path(avaliacao.__file__).parents[2] / "docs" / "avaliacoes" / "busca.md"`, ou conferir `inspect.signature(avaliacao.main).parameters["saida"].default`. Não toca no banco nem no Gemini. |
| 2 | Decisão de Julia, conteúdo | R13 pergunta por chá revelação, mas `P005` é chá de bebê. A resposta honesta seria "não, mas fizemos um chá de bebê" | `referencia_busca.jsonl:13`; `pedidos_anteriores.jsonl:5` | Trocar por um sinônimo de verdade, como "Já fizeram lembrancinha para chá de fraldas?", ou manter e registrar que é uma pergunta de vizinhança. |
| 3 | Decisão de Julia, conteúdo | R01, R06 e R08 têm uma segunda seção que também responde, em `tabela_precos.md`. Se a busca trouxer essa seção primeiro, a medição conta erro | `referencia_busca.jsonl:1`, `:6`, `:8` | Ou incluir a seção da tabela em `relevantes`, sabendo que isso muda o teto de recall@1 para 0,5, ou reescrever a pergunta para apontar só o cardápio. Decidir antes da medição. |
| 4 | Menor | BUS-02 só tem teste de banco; sem banco, a troca de `consulta` por `documento` passa | `tb:72`; S3 | Teste sem banco com uma conexão falsa cujo `execute(...).fetchall()` devolve `[]`, afirmando `provedor.chamadas == [{"textos": [...], "uso": "consulta", "dimensao": 768, "titulo": None}]`. |
| 5 | Menor, precisão da spec | Os tipos não têm definição. R08 e R14 são quase literais para `sinonimo`; R16, R17 e R19 pedem um valor em vez de citar um, como R15 e R18 | `referencia-busca/spec.md:37`; `data/confeitaria_ficticia/README.md:16` | Definir cada tipo em uma linha no README dos dados e reclassificar as perguntas que não encaixam. |
| 6 | Cosmético | Status desatualizados: métricas "Pendente"; objetivos sem marcar nas 3 specs; suposições "Não" confirmadas | `metricas-busca/spec.md:48`; `busca/spec.md:9-10`; `referencia-busca/spec.md:9-10`; `metricas-busca/spec.md:9-10` | Atualizar depois desta validação e da revisão de Julia. |
| 7 | Menor, precisão da spec | A spec não diz o que o comando de busca faz com pergunta vazia ou `k` menor que 1; hoje sai traceback, depois de abrir a conexão | `busca.py:52-56` | Definir na spec (por exemplo, mensagem de erro e código 2) ou registrar que o traceback é aceito. |
| 8 | Cosmético, precisão da spec | "Distância com 4 casas" não define o separador; o comando usa ponto e a nota usa vírgula | `busca/spec.md:56`; `busca.py:63`; `02-busca.md:34-37` | Fixar o ponto na spec, ou alinhar a nota. |
| 9 | Cosmético | `pytest.raises(..., match=...)` aceita mensagem com texto a mais | `tb:117` | Usar `match=re.escape(mensagem) + "$"` ou comparar `str(erro.value) == mensagem`. |
| 10 | Cosmético | O texto da divisão no relatório está fixo e pode ficar desatualizado se a divisão mudar | `avaliacao.py:89` | Manter, com um comentário que aponte `indexacao.dividir_markdown` e `dividir_jsonl`. |

### Lições sugeridas

`scripts/lessons.py` não existe neste repositório, então nenhuma lição foi gravada.

1. Quando um caminho de saída padrão é requisito, teste o padrão, não só o parâmetro que o teste injeta.
2. Requisito que só depende do dublê, como a chamada ao provedor, não deve ficar preso a um teste de banco.
3. Gabarito com uma resposta só por pergunta precisa conferir se outra seção também responde; senão a medição pune a busca por acertar.

---

## Rastreabilidade proposta

Não alterei nenhuma `spec.md`.

| Requisito | Status anterior | Novo status |
|---|---|---|
| BUS-01 a BUS-07 | Implementado | Verificado, com BUS-01, BUS-02, BUS-05 e o caso de borda sem execução local por falta de banco |
| REF-01 a REF-04 | Implementado | Verificado; conteúdo pendente da revisão de Julia (gaps 2, 3 e 5) |
| MET-01 a MET-04 | Pendente | Verificado |
| MET-05 | Pendente | Precisa de correção (gap 1) |

---

## Resumo

**Geral:** #19 e #20 prontos, com ressalvas. #21 não está pronto por uma lacuna menor de teste.

**Critérios:** 16 de 16 com citação; 13 PASS, 2 PASS com ressalva e 1 com gap parcial (MET-05).
**Sensor:** 21 de 26 mortas; 4 não medidas sem banco; 1 sobrevivente (S20). O controle D1r sobreviveu, como esperado.
**Build:** 161 aprovados, 0 falhas, 44 pulados esperados; ruff sem erros. +82 testes.

**O que funciona:** validação de entrada sem chamar o provedor, saída e código de saída do comando de busca, recall sem duplicatas, recíproca com limite de 5, acerto por origem e texto, médias por tipo, relatório com 3 casas e `nenhum`, e a estrutura do gabarito.

**Próximos passos:** corrigir o gap 1 (e, se quiser, o 4). Julia revisa as perguntas (gaps 2, 3 e 5) antes da medição real. Depois, decide sobre commit deste relatório, push e PR.
