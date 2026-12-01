# Indexação dos documentos: validação

**Data:** 2026-12-01
**Spec:** `.specs/features/indexacao/spec.md`
**Faixa:** `d5d4b0d..c1ce792`, na branch `feat/18-indexar-documentos`
**Verificador:** subagente independente; não escreveu este código.

**Resultado: PASS, com ressalvas menores.** Os 13 requisitos e os 2 casos de borda têm citação, e o asserido bate com a spec. O build passa. As 15 mutações pedidas morreram. As ressalvas são lacunas de teste e de status, sem defeito de produção.

---

## Regras desta rodada

- **Banco:** só pelos testes do projeto, em esquema temporário. Sem SQL avulso, sem sondas e sem rodar `python -m encomendas_os.indexacao` ou `python -m encomendas_os.migracoes`.
- **Gemini:** a API real não foi chamada. `GEMINI_API_KEY` foi passada vazia pelo dicionário de ambiente do `subprocess`, e os 2 testes reais foram pulados.
- **Segredos:** a saída dos comandos passou por filtro de `postgres://`, `postgresql://` e `AIza...`. O diff não tem URL real nem chave. A única URL é a fictícia do CI, que já existia.
- **Tempo:** todo `subprocess.run` teve limite de 240 s (400 s no build). Nenhum estourou. A mutação de dimensão rodou por último, só com `tests/test_indexacao.py`.
- **Árvore real:** `git status` limpo antes e depois. Este relatório é o único arquivo novo, sem commit.

---

## Conclusão das tarefas

| Tarefa | Status | Notas |
|---|---|---|
| T1 | Feita | `tasks.md:41` marcada. |
| T2 | Feita | `tasks.md:48` marcada. |
| T3 | Feita | `tasks.md:55` marcada. |
| T4 | Feita | `tasks.md:62` marcada. |
| T5 | Feita, com evidência parcial | `tasks.md:70` marcada. A execução real no Neon não foi repetida, pois as regras proíbem rodar o comando. O resultado declarado está em `docs/aprendizados/01-indexacao.md:37-46`. |

---

## Critérios ancorados na spec

Arquivos: `tests/test_indexacao.py` (abreviado `ti`), `tests/test_migracoes.py` (`tm`) e `tests/test_provedores.py` (`tp`).

| Critério | Resultado definido na spec | `arquivo:linha` e asserção | Resultado |
|---|---|---|---|
| IDX-01 | `embedding` do tipo `vector(768)`, sem nulo | `tm:379`: `linha == ("public.vector(768)",)`; `tm:352`: `("trechos", "embedding"): "USER-DEFINED"`; `tm:367`: `{nulo ...} == {"NO"}` | PASS |
| IDX-02 | Visão devolve só os trechos do maior `id` de cada origem, com 7 colunas | `tm:398`: `linhas == [(trecho_atual, atual, "cardapio.md", "Cardápio novo", 0, "novo"), (trecho_outro, ...)]`; `tm:319` com o parâmetro `trechos_vigentes`: as 7 colunas; `tm:330`: `("trechos_vigentes", "VIEW")` | **PASS com ressalva.** O valor de `embedding` na visão não é conferido, só a presença da coluna (gap 2). |
| IDX-03 | Uma seção `##` por trecho, com título e corpo, sem espaços nas pontas; introdução sem a linha `# `; seções sem corpo ignoradas; `###` dentro da seção; `ordem` a partir de 0 | `ti:39`: `dividir_markdown(MARKDOWN) == ["Confeitaria fictícia.", "## Bolos\n\n- Bolo de chocolate\n\n### Tamanhos\n\nPor quilo.", "## Doces\n\nBrigadeiro."]`; `ti:47`: sem introdução; `ti:155`: `[(0, ...), (1, ...)]` | PASS. Lacuna de precisão menor na spec (gap 4). |
| IDX-04 | Uma linha não vazia por trecho, sem espaços nas pontas | `ti:54`: `dividir_jsonl(texto) == ['{"id": "P001"}', '{"id": "P002"}']`, com linha vazia e espaços na entrada | PASS |
| IDX-05 | Título da primeira linha `# `; sem ela, o nome do arquivo | `ti:58`: `== "Cardápio"`, com a linha `# ` depois de outra; `ti:62`: `== "pedidos.jsonl"`; `ti:91-96`: títulos reais dos 4 arquivos | PASS |
| IDX-06 | `\r\n` vira `\n`; `hash` é SHA-256 hexadecimal do texto em UTF-8 | `ti:73`: `unix.hash == windows.hash == esperado`, com `esperado = sha256(...).hexdigest()`; `ti:74`: `windows.conteudo == "# Título\n\n## A\n\nTexto\n"` | PASS |
| IDX-07 | Documento com `origem`, `titulo`, texto e `hash`; um trecho por divisão com o vetor certo; uma chamada por documento, uso `documento`, dimensão 768, com o título | `ti:144`: `== [("politicas.md", 2)]`; `ti:145-147`: um documento na origem, `(titulo, conteudo) == ("Políticas", texto)`, `hash_ == sha256(...)`; `ti:155`: trechos e ordem; `ti:159`: `[[1.0] * 768, [2.0] * 768]`; `ti:160-167`: `provedor.chamadas == [{"textos": [...], "uso": "documento", "dimensao": 768, "titulo": "Políticas"}]` | PASS |
| IDX-08 | Nada gravado, provedor não chamado, resultado "sem mudanças" | `ti:178`: `== [("politicas.md", None)]`; `ti:179`: `len(provedor.chamadas) == 1`; `ti:180-181`: contagens `(1,)`; `ti:264`: `None` vira `"politicas.md: sem mudanças"` | PASS |
| IDX-09 | Novo documento gravado, anterior mantido, visão só com os trechos novos | `ti:193`: `== [("politicas.md", 1)]`; `ti:194`: `len(documentos_da_origem(...)) == 2`; `ti:195`: `vigentes(esquema) == [("politicas.md", 0, "## Prazos\n\n5 dias.")]` | **PASS com ressalva.** Os trechos da versão anterior não são conferidos (gap 1). |
| IDX-10 | Documento antigo com o mesmo `hash` apagado e regravado, virando o vigente | `ti:207`: `== [("politicas.md", 1)]`; `ti:209`: `versoes == [novo, antigo]`, em ordem de `id`; `ti:210`: visão com `"3 dias."`; `ti:211`: 3 chamadas | PASS. A remoção dos trechos antigos vem da cascata, já coberta por MIG-08. |
| IDX-11 | Nada do arquivo gravado; erro cita o arquivo; anteriores da execução mantidos | `ti:219`: `pytest.raises(RuntimeError, match="politicas.md")`; `ti:224`: `vigentes(...) == [("cardapio.md", 0, "## Bolos\n\nChocolate.")]`; `ti:225`: `documentos_da_origem(..., "politicas.md") == []` | PASS |
| IDX-12 | `title: {titulo} \| text: {trecho}`; sem título, `title: none \| text: {trecho}` | `tp:96`: `preparar_texto("bolo de cenoura", "documento", "Cardápio") == "title: Cardápio \| text: bolo de cenoura"`; `tp:106`: os dois textos enviados ao cliente; `tp:74` e `tp:91`: `title: none` sem título | PASS |
| IDX-13 | Indexa os 4 arquivos com a pooled; uma linha por arquivo nos dois formatos; sem URL nem chave | `ti:261`: `pedidos == [False]`; `ti:262`: `autocommit_ao_indexar == [True]`; `ti:264`: `capturado.out == "cardapio.md: 5 trechos indexados\npoliticas.md: sem mudanças\n"`; `ti:265`: `capturado.err == ""`; `ti:91-96`: os 4 arquivos de `ARQUIVOS` | **PASS com ressalva.** A ausência de URL e chave só é provada no caminho de sucesso (gap 3). Os 4 arquivos vêm do padrão de `indexar`, e o dublê de `ti:250` recusaria outra lista. |

**Status:** 13 de 13 com citação. 10 PASS e 3 PASS com ressalva.

---

## Casos de borda

- [x] **`\r\n` dá o mesmo `hash` que `\n`.** `ti:73`. Mutação S9 morta.
- [x] **Menos vetores que trechos não grava nada.** `ti:232`: `pytest.raises(RuntimeError, match="politicas.md")`; `ti:235-236`: contagens `(0,)`. Mutação S4 morta.

---

## Mudanças nos testes de MIG

A spec de banco mudou de propósito (`.specs/features/banco-e-migracoes/spec.md:65` e `:71`). Conferi cada ajuste em `tests/test_migracoes.py`:

| Ajuste | Segue a spec? | Enfraquece algo? |
|---|---|---|
| Fixtures `conexao_isolada`, `esquema` e `conferir_isolamento` movidas para `tests/conftest.py:8-33` | Sim | Não. O corpo é idêntico ao anterior, inclusive a conferência de `-pooler` e do `search_path`. |
| `trechos` ganha `embedding`; `trechos_vigentes` entra no teste de colunas (`tm:296-319`) | Sim, MIG-04 e IDX-02 | Não. A asserção segue de igualdade exata. |
| Teste de tabelas passa a conferir também o tipo (`tm:330`) | Sim | Não. Ficou mais forte: tabela e visão são distinguidas. |
| Teste de tipos e nulos filtra só tabelas (`tm:339-367`) | Sim. MIG-11 agora diz "nenhuma coluna de tabela" | Não. Colunas de visão sempre aparecem como anuláveis. O tipo exato do vetor fica em `tm:379`. |
| `criar_trecho` grava um vetor fictício e devolve o `id` | Sim, a coluna é `NOT NULL` | Não |
| Listas de migrações incluem `0003` (`tm:268`, `:476-480`) | Sim | Não |

---

## Sensor de discriminação

**Profundidade:** P0, integridade de dados, com 15 mutações manuais.

**Controles:** cópia temporária dos arquivos de `git ls-files`, com `PYTHONPATH` no `src` da cópia. `encomendas_os.__file__`, `indexacao.__file__` e `provedores.__file__` vieram da cópia. Sem mutação, os 3 arquivos de teste deram 67 aprovados e 2 pulados na cópia. As URLs do banco foram lidas do `.env` só para o ambiente do processo, sem impressão. A cópia foi apagada ao final.

**Modo:** cada mutação rodou só os testes do módulo mutado.

| ID | Local | Mutação | Testes | Resultado |
|---|---|---|---|---|
| S1 | `0003:9` | Visão sem o filtro de `max(id)` | `ti`, `tm` | Morta (3) |
| S2 | `indexacao.py:81-82` | Sem o retorno antecipado quando o `hash` bate | `ti` | Morta (1) |
| S3 | `indexacao.py:90-93` | Sem o `DELETE` antes de regravar | `ti` | Morta (1) |
| S4 | `indexacao.py:102` | `zip` sem `strict` | `ti` | Morta (1) |
| S5 | `indexacao.py:44` | Markdown mantém seções só com título | `ti` | Morta (1) |
| S6 | `indexacao.py:32` | Markdown mantém a linha `# ` | `ti` | Morta (6) |
| S7 | `indexacao.py:50` | `.jsonl` mantém linhas vazias | `ti` | Morta (3) |
| S8 | `indexacao.py:86` | Título não vai ao provedor | `ti` | Morta (2) |
| S9 | `indexacao.py:62` | `\r\n` sem normalizar | `ti` | Morta (5) |
| S10 | `indexacao.py:86` | Uso `consulta` em vez de `documento` | `ti` | Morta (1) |
| S12 | `indexacao.py:132` | Comando usa a conexão direta | `ti` | Morta (1) |
| S13 | `indexacao.py:133` | Comando sem autocommit | `ti` | Morta (1) |
| S14 | `indexacao.py:126` | Erro sem o nome do arquivo | `ti` | Morta (2) |
| S15 | `provedores.py:47` | `preparar_texto` ignora o título | `tp` | Morta (2) |
| S11 | `indexacao.py:15` | Dimensão 3072, por último | `ti` | Morta (6) |

**Resultado:** 15 de 15 mortas. Nenhuma ficou sem medição, e nenhuma estourou o tempo.

**Observações:**

- **S9:** neste Windows, `write_text` grava `\r\n`, então os testes de gravação também pegam a falha. No Linux do CI, só `ti:65-74` a pega, o que basta.
- **S4, S5, S7 e S9** precisaram de segunda execução, porque o primeiro script perdeu as barras invertidas das buscas e não aplicou a mutação. Na segunda, todas foram aplicadas e medidas.

---

## Qualidade do código

| Princípio | Status |
|---|---|
| Código mínimo | OK |
| Mudanças cirúrgicas | OK. Os 12 arquivos do diff batem com as tarefas. Em `provedores.py`, só o parâmetro `titulo`. |
| Sem escopo extra | OK |
| Segue os padrões do repositório | OK. Mesmo modelo de comando de `migracoes.py`, com saída só no fim. |
| Valores asseridos batem com a spec | OK |
| Cobertura por camada | OK, com as ressalvas de IDX-02, IDX-09 e IDX-13. |
| Todo teste liga a um requisito | OK. `ti:87-96` liga a IDX-05 e IDX-13 (os 4 arquivos reais). |
| Orientações seguidas: `CLAUDE.md`, `pyproject.toml` | OK. Sem host do Neon, senha ou chave no diff. |

**Observações, sem bloqueio:**

- **`from conftest import conferir_isolamento` (`tm:15`)** depende de o pytest pôr `tests/` no `sys.path`, o padrão atual. Quebraria com `--import-mode=importlib`.
- **`ProvedorFalso` tem dimensão padrão 3072 (`ti:107`)**, o que é bom: o teste não passa por acaso se o código esquecer de enviar 768.
- **Falha no meio do comando:** os arquivos já gravados ficam no banco, mas `main()` só imprime no fim (`indexacao.py:135-139`). A spec não pede saída parcial.

---

## Verificação de build

- **Comando:** `ruff check . --no-cache` e `pytest -p no:cacheprovider -q --tb=short -rs`, na pasta real, com `CI=true` e `GEMINI_API_KEY=""` passados pelo dicionário de ambiente do `subprocess`.
- **ruff:** saída 0. `All checks passed!`
- **pytest:** saída 0. 120 aprovados, 0 falhas, 3 pulados, 1 aviso, em 40,7 s.
- **Pulados, todos esperados:**
  - `tests/test_banco.py:83`: o CI não tem o `-pooler` do Neon.
  - `tests/test_provedores.py:159` e `:164`: testes reais do Gemini, sem chave.
- **Aviso:** `RuntimeWarning` do `runpy` em `test_python_m_aplica_as_migracoes_do_projeto`, o mesmo da validação anterior. Não afeta o resultado.
- **Testes antes da feature:** 103 (`d5d4b0d`, coletados de uma extração temporária).
- **Testes depois:** 123 (120 aprovados e 3 pulados).
- **Diferença:** +20. São 15 em `ti`, 3 em `tm` (2 testes e 1 parâmetro) e 2 em `tp`. Nenhum teste foi removido.

**Não verificado nesta rodada:**

- A indexação real no Neon e a segunda execução sem mudanças, por regra.
- O estado final do banco real (documentos, trechos, esquemas `teste_%`), por exigir consulta própria.
- O CI real no GitHub e o build no Linux.
- A chamada real ao `gemini-embedding-2` com o prefixo `title:`.

---

## Planos de correção

Nada foi corrigido. Nenhum item bloqueia o card.

| # | Gravidade | Lacuna | Evidência | Correção proposta |
|---|---|---|---|---|
| 1 | Menor | IDX-09 diz que o anterior é mantido, mas o teste confere só a linha em `documentos`, não os trechos dele | `ti:194` | Afirmar `SELECT count(*) FROM trechos` igual a 2, ou os trechos do primeiro `id`. |
| 2 | Menor | A visão não tem o valor de `embedding` conferido | `tm:391-402` | Incluir `embedding::text` no `SELECT` e comparar com `VETOR_FICTICIO`. |
| 3 | Menor | Sem URL e sem chave só no caminho de sucesso do comando | `ti:264-265` | Testar `main()` com `indexar` falhando e afirmar que a saída não traz o marcador de URL nem de chave. Não toca no banco. |
| 4 | Menor, precisão da spec | IDX-03 não define texto antes da linha `# ` nem uma segunda linha `# `. O código põe o primeiro na introdução e mantém a segunda | `spec.md:50`, `indexacao.py:32` | Definir os dois casos na spec, ou registrar que os arquivos atuais não os têm. |
| 5 | Decisão de Julia | As suposições seguem "Não" confirmadas e o texto diz que aguardam confirmação | `spec.md:30-37`, `:39` | Confirmar ou ajustar cada suposição. |
| 6 | Cosmético | Status desatualizados: objetivos sem marcar, rastreabilidade "Pendente" e tarefas "planejado", com todas as tarefas feitas | `spec.md:9-11`, `:89-93`; `tasks.md:5` | Atualizar depois desta validação. |
| 7 | Cosmético | Import direto de `conftest` | `tm:15` | Manter, ou mover `conferir_isolamento` para um módulo de apoio dos testes. |

### Lições sugeridas

`scripts/lessons.py` não existe neste repositório, então nenhuma lição foi gravada.

1. Ao escrever buscas de mutação dentro de heredoc, confira se as barras invertidas chegaram ao script; mutação não aplicada parece sobrevivente ou some.
2. Quando a spec diz "o anterior DEVE ser mantido", afirme o registro e os dependentes dele.
3. Testes no Windows com `write_text` gravam `\r\n`; isso fortalece a cobertura local, mas o CI no Linux não repete.

---

## Rastreabilidade proposta

Não alterei `spec.md`.

| Requisito | Status anterior | Novo status |
|---|---|---|
| IDX-01 a IDX-13 | Pendente | Verificado |

---

## Resumo

**Geral:** pronto, com ressalvas menores.

**Critérios:** 13 de 13 com citação; 10 PASS e 3 PASS com ressalva. Casos de borda: 2 de 2.
**Sensor:** 15 de 15 mortas; nenhuma sem medição.
**Build:** 120 aprovados, 0 falhas, 3 pulados esperados; ruff sem erros. +20 testes.

**O que funciona:** coluna e visão, divisão de Markdown e `.jsonl`, título, normalização e hash, gravação com versões, volta a conteúdo antigo, falha sem gravação parcial, título no prefixo do Gemini e comando na pooled com autocommit.

**Próximos passos:** Julia decide sobre as suposições da spec e as lacunas menores, e depois sobre commit deste relatório, push e PR.
