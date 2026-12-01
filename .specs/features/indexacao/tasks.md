# Indexação dos documentos: tarefas

**Spec:** `.specs/features/indexacao/spec.md`
**Design:** dispensado; não há decisão de arquitetura além das suposições da spec.
**Status:** implementado e verificado; ver `validation.md`

## Matriz de cobertura

Orientações: `CLAUDE.md` e `pyproject.toml`.

| Camada | Teste | Expectativa | Local | Comando |
|---|---|---|---|---|
| Esquema SQL | Integração | IDX-01, IDX-02 e os ajustes de MIG-04 e MIG-11, em esquema temporário | `tests/test_migracoes.py` | `pytest` |
| Provedor | Unitário | IDX-12, com cliente falso | `tests/test_provedores.py` | `pytest` |
| Divisão | Unitário | IDX-03 a IDX-06, sem banco | `tests/test_indexacao.py` | `pytest` |
| Gravação | Integração | IDX-07 a IDX-11, em esquema temporário e com provedor falso | `tests/test_indexacao.py` | `pytest` |
| Comando | Unitário | IDX-13, com conexão e provedor falsos | `tests/test_indexacao.py` | `pytest` |

Os testes de banco são pulados sem URLs; no CI, rodam no banco do Docker Compose.

## Comandos de verificação

| Nível | Comando |
|---|---|
| Rápido e completo | `pytest` |
| Build | `ruff check .` e `pytest` |

## Ordem de execução

```
T1 → T2 → T3 → T4 → T5
```

## Tarefas

### T1: Coluna de vetor e visão dos vigentes

- **Onde:** `migrations/0003_embeddings_e_vigentes.sql`, `tests/test_migracoes.py`, `.specs/features/banco-e-migracoes/spec.md`
- **Requisitos:** IDX-01, IDX-02
- **Commit:** `feat: adiciona coluna de vetor e visão dos trechos vigentes`
- [x] Coluna, visão e testes de esquema atualizados

### T2: Título no prefixo do documento

- **Onde:** `src/encomendas_os/provedores.py`, `tests/test_provedores.py`
- **Requisitos:** IDX-12
- **Commit:** `feat: envia o título do documento ao gerar vetores`
- [x] Título no prefixo e testes passando

### T3: Leitura e divisão dos arquivos

- **Onde:** `src/encomendas_os/indexacao.py`, `tests/test_indexacao.py`
- **Requisitos:** IDX-03 a IDX-06
- **Commit:** `feat: divide os documentos da confeitaria em trechos`
- [x] Divisão, título e hash cobertos

### T4: Gravação com versões

- **Onde:** `src/encomendas_os/indexacao.py`, `tests/test_indexacao.py`
- **Requisitos:** IDX-07 a IDX-11
- **Commit:** `feat: grava documentos e trechos com vetores`
- [x] Gravação, repetição, nova versão, volta e falha cobertas

### T5: Comando e indexação real

- **Onde:** `src/encomendas_os/indexacao.py`, `tests/test_indexacao.py`, `README.md`, `docs/aprendizados/01-indexacao.md`
- **Requisitos:** IDX-13
- **Verificação:** build, mais a execução real no Neon duas vezes
- **Commit:** `feat: adiciona comando de indexação`
- [x] Comando aplicado no banco real, e a segunda execução não grava nada
