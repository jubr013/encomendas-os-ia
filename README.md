# Encomendas OS com IA

Projeto de portfólio de AI Engineering: transformar conversas de WhatsApp de pequenos negócios que vendem por encomenda em pedidos e orçamentos estruturados, sempre com confirmação humana.

> **Status:** em construção. Por enquanto há o ambiente Python, os dados fictícios, a conexão com o banco e as migrações. Todos os dados do projeto são fictícios.

## Objetivos de aprendizado

- Construir RAG em Python, começando sem framework e medindo cada melhoria.
- Criar um servidor MCP com FastMCP integrado ao PostgreSQL.
- Avaliar agentes e modelos com conjuntos de referência, não só verificar se o código executa.

## Stack planejada

| Camada | Tecnologia |
|---|---|
| RAG, agente, API e MCP | Python 3.12 e FastMCP |
| Banco e busca vetorial | PostgreSQL com pgvector, no Neon |
| LLM e embeddings | Gemini, nível gratuito |
| Interface | React, TypeScript e Tailwind |
| Reprodutibilidade | Docker Compose, executado no GitHub Actions |

## Documentação

- [Plano de acordo com a ementa](docs/02-plano-pela-ementa.md)
- [Provedores e ambiente](docs/03-provedores-e-ambiente.md)
- [Gestão do projeto](docs/04-gestao-do-projeto.md)
- [Dados fictícios](data/confeitaria_ficticia/README.md)

## Como rodar

Requer Python 3.12 ou superior. Os comandos abaixo são para PowerShell, no Windows.

O ambiente virtual fica fora da pasta do projeto para não ser sincronizado, caso ela esteja no OneDrive ou em serviço parecido.

```powershell
py -3.12 -m venv "$env:USERPROFILE\.venvs\encomendas-os-ia"
& "$env:USERPROFILE\.venvs\encomendas-os-ia\Scripts\Activate.ps1"
python -m pip install -e ".[dev]"
```

Para verificar:

```powershell
pytest
ruff check .
```

Os testes de banco são pulados quando as URLs não estão configuradas. No CI, eles rodam em um PostgreSQL com pgvector, criado pelo `docker-compose.yml`.

Para usar o banco, copie `.env.example` para `.env`, preencha as URLs do Neon e aplique as migrações:

```powershell
python -m encomendas_os.migracoes
```

Para indexar os documentos da confeitaria, preencha também `GEMINI_API_KEY` no `.env` e rode:

```powershell
python -m encomendas_os.indexacao
```

O comando imprime uma linha por arquivo. Rodar de novo sem mudar os arquivos não grava nada nem chama o Gemini.

Para buscar os trechos mais próximos de uma pergunta:

```powershell
python -m encomendas_os.busca "qual o prazo para um bolo com tema?" --k 3
```

O `--k` define quantos trechos aparecem; o padrão é 5. Cada resultado mostra o arquivo, a posição do trecho e a distância de cosseno: quanto menor, mais próximo.

Para medir a busca com o gabarito de `data/confeitaria_ficticia/referencia_busca.jsonl`:

```powershell
python -m encomendas_os.avaliacao
```

O comando calcula recall@1, recall@3, recall@5 e MRR e grava o relatório em `docs/avaliacoes/busca.md`.
