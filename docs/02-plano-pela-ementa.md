# Encomendas OS: plano de acordo com a ementa

**Data:** 04/11/2026
**Fonte:** `Unipds.pdf`, "Ementa Engenharia de Software em IA Aplicada" (19 páginas)
**Status:** em execução; Sprints 1 e 2 concluídas. Roteiro reordenado em 01/12/2026, com a fatia vertical primeiro

## 1. Como a ementa se aplica

O projeto segue o **Módulo 11, Projeto Integrador (Capstone)**, que pede um Micro-SaaS com três entregas e uma defesa técnica. Os demais módulos entram como matéria aplicada em partes do produto.

**Vínculo:** estudo guiado por conta própria, definido por Julia em 04/11/2026. Não há avaliação nem prazo do curso; a ementa é roteiro, não exigência, e desvios não precisam de aprovação.

**Direção:** Organização com IA para confeitaria sob encomenda é o núcleo deste portfólio, por decisão de Julia em 05/11/2026, e isso não valida um produto comercial.

**Objetivo principal:** portfólio público no GitHub para vagas de Applied AI e AI Engineer, por decisão de Julia em 01/12/2026. O projeto precisa demonstrar engenharia de software aplicada à IA, não só o uso de um modelo, e fechar as lacunas de Python, RAG, PostgreSQL, Docker e implantação.

## 2. Roteiro pelas entregas do Capstone

**Ordem definida em 01/12/2026: fatia vertical primeiro.** Um fluxo completo e demonstrável vem antes de aprofundar o RAG: o agente em CLI já nasce com os requisitos de produção, depois vêm MCP, interface, README e implantação, e por último os passos avançados do RAG. O custo aceito é chegar mais tarde à parte avançada do RAG; o ganho é ter algo demonstrável muito antes. A busca dos passos 1 e 2 do roteiro de RAG basta como ferramenta do agente até lá.

| Etapa do Capstone | O que construir no Encomendas OS | Módulos de apoio | Pronto quando |
|---|---|---|---|
| **Unidade 1:** ideação e arquitetura | Problema, público, proposta de valor, arquitetura, backlog, marcos e decisões de stack | 1, 7, 8 (Unidade 1) | Documentos e backlog revisados por Julia |
| **Entrega 1:** RAG e agente em CLI (Python) | Base fictícia e busca (passos 1 e 2 do RAG, concluídos na Sprint 2); agente que lê uma conversa e propõe pedido e orçamento, com os requisitos de produção marcados como Entrega 1 na tabela abaixo; README reescrito em inglês e em português | 1, 2, 4 (Unidades 1 a 5), 8 (Unidade 4) | CLI propõe pedido e orçamento para as conversas de `conversas.jsonl`; golden scenarios e LLM-as-judge rodam com um comando e geram relatório |
| **Entrega 2:** API e MCP (Python) | Servidor FastMCP com ferramentas para buscar na base, consultar preços e criar e consultar pedidos; API documentada com contrato OpenAPI; o agente consome as ferramentas pelo MCP | 3, 4 (Unidades 3, 6 e 7) | Cliente MCP cria e consulta pedidos; testes de contrato e de falha das ferramentas passam |
| **Entrega 3:** interface e implantação | UI em React, TypeScript e Tailwind, mobile-first, com streaming, cancelamento e aprovação humana; Playwright com o LLM simulado; modo demo sem chave; implantação gratuita | 5, 6 (Unidade VIII), 3 (segurança), 10 | Solução no ar, com o agente interagindo pela interface via MCP |
| **Unidade 5:** defesa técnica | README completo em inglês (`README.md`) e em português (`README.pt-BR.md`), com link de um para o outro, GIF, diagrama em Mermaid e trade-offs; demonstração e justificativa das decisões | 11, 12 | Apresentação ensaiada e documentação completa |
| **Depois da fatia:** RAG avançado | Passos 3, 4, 5, 7 e 8 do roteiro de RAG, cada um medido contra a avaliação | 2 (RAG avançado) | Cada passo adotado ou descartado com base nas métricas |

### Requisitos de produção

O que separa um sistema de IA de uma chamada a um modelo. Cada item entra nos critérios de aceite dos cards da entrega indicada:

| Requisito | Entrega |
|---|---|
| Saída estruturada validada por schema (Pydantic), sem interpretar texto solto | 1 |
| Repetição com espera, limite de tempo e falha clara quando o provedor não responde | 1 |
| Limite de passos e de tokens do agente, e tratamento de falha de ferramenta | 1 |
| Guardrails determinísticos antes e depois do modelo, falhando fechado: entrada suspeita de prompt injection, valores fora da tabela, dados sensíveis nos logs | 1 |
| Golden scenarios com casos normais, de borda, fora de escopo e de prompt injection | 1 |
| LLM-as-judge e asserções determinísticas, com relatório para detectar regressão quando o prompt muda | 1 |
| Registro por etapa de latência, tokens, custo estimado e ferramenta acionada; ferramenta hospedada de observabilidade a avaliar | 1 |
| Verificação de tipos no CI (mypy ou pyright) | 1 |
| Ferramentas MCP com schemas, validação de parâmetros, erros estruturados e permissão: criar pedido exige aprovação humana | 2 |
| Comparação de um segundo provedor gratuito no mesmo eval, usando a interface `Provedor` | 2 |
| Streaming com cancelamento e estados de erro na interface | 3 |
| Playwright cobrindo o fluxo principal com o LLM simulado, sem gastar cota no CI | 3 |
| Modo demo sem chave de API, para quem só quer ver a interface | 3 |
| Execução com um comando documentada no README, com Docker Compose subindo o banco | 3 |

### O RAG precisa de uma função real

O Capstone coloca o RAG no centro, mas extrair um pedido de uma conversa não depende dele. Para que não fique artificial, ele deve responder ao que muda de negócio para negócio: **cardápio, tabela de preços, regras de sinal e prazo, e pedidos parecidos já feitos**.

Exemplo: uma cliente pede um bolo temático para 30 pessoas. O agente estrutura o pedido, busca os preços e casos semelhantes daquela confeitaria e propõe um orçamento, que só é enviado após aprovação humana.

### Stack e objetivo de aprendizado

Objetivo definido por Julia: fortalecer Python e RAG, sem abandonar React, TypeScript e Tailwind.

| Camada | Tecnologia | Papel para Julia |
|---|---|---|
| RAG, agente, avaliações, API e MCP | Python e FastMCP | **Foco de aprendizado** |
| Banco e busca vetorial | PostgreSQL, com pgvector a avaliar | **Foco de aprendizado** |
| Interface | React, TypeScript e Tailwind | Ponto forte; entrega rápida e demonstração |
| Ligação entre as camadas | Contrato OpenAPI da API, com tipos TypeScript gerados a partir dele (a avaliar) | Conecta o que é novo ao que já é familiar |

### Construir o RAG para aprender

Cada passo começa sem framework de RAG, para que a mecânica fique visível, e só avança quando a avaliação mostrar ganho:

1. **Busca básica:** dividir os documentos, gerar embeddings, gravar no Postgres e buscar por similaridade. *Concluído na Sprint 2.*
2. **Medição:** criar perguntas de referência e medir recall@k e MRR antes de qualquer otimização. *Concluído na Sprint 2.*
3. **Divisão dos documentos:** comparar estratégias de chunking pelas métricas. *Depois da fatia.*
4. **Busca híbrida:** combinar busca textual e vetorial, útil para nomes de produtos e valores exatos. *Depois da fatia.*
5. **Reranking:** adicionar só se as métricas justificarem. *Depois da fatia.*
6. **Resposta:** avaliar se o orçamento se apoia no que foi recuperado e se os valores conferem com a tabela. *Entrega 1, junto com os evals do agente.*
7. **RAG com agente:** deixar o agente decidir o que buscar, em comparação com o fluxo fixo. *Depois da fatia.*
8. **Framework:** reescrever uma parte com LangChain ou similar, para comparar com a versão manual. *Depois da fatia.*

Antes dos passos 3 a 5, o gabarito precisa de mais documentos e de perguntas ambíguas: a busca já está no teto do gabarito atual, então nenhuma melhoria apareceria na métrica.

### Outros encaixes naturais

| Tema da ementa | Uso no produto |
|---|---|
| Multimodal e OCR (Módulo 2) | Ler prints e transcrever áudios de WhatsApp |
| Human-in-the-loop e guardrails (Módulos 4 e 8) | Confirmar pedido, valor e data antes de salvar ou enviar; ver [requisitos de produção](#requisitos-de-produção) |
| Roteamento de modelos e cache (Módulo 8) | Controlar o custo por pedido |
| Observabilidade (Módulos 2 e 4) | Registrar chamadas, latência, tokens e custo; ver [requisitos de produção](#requisitos-de-produção) |
| Riscos legais e de dados (Módulo 10) | LGPD e tratamento de dados de clientes |
| Fine-tuning (Módulo 9) | Testar contra o modelo base, só se a avaliação indicar necessidade |

### Módulos sem aplicação direta no produto

Valem como estudo, sem forçar uso no MVP:

- **Módulo 1:** redes neurais em JavaScript e ML em vídeo e jogos.
- **Módulo 6:** Kubernetes, AIOps e FinOps. Só a parte de CI/CD é necessária ao Capstone.
- **Módulo 7:** ferramentas de gestão. O projeto usa só o que apoia o próprio backlog.
- **Módulo 4, Unidade 9, e Módulo 8, Unidade 3:** multiagente. O Capstone admite "múltiplos agentes ou LLMs", então um fluxo simples basta.
- **Módulo 12:** carreira, para a fase final.

## 3. Conflitos com o briefing e as regras do negócio

| Tema | Briefing ou regras | Ementa | Encaminhamento |
|---|---|---|---|
| Linguagem | Python | JavaScript nos módulos práticos; o Capstone não fixa a linguagem do back-end | **Definido:** Python no back-end; exemplos do curso precisam ser adaptados |
| Servidor MCP | FastMCP | MCP em JavaScript/TypeScript | **Definido:** FastMCP |
| Papel do MCP | Servidor no back-end | Também MCP na aplicação e na interface (Entregas 2 e 3) | Começar pelo servidor; MCP na interface fica como etapa de estudo posterior |
| Orquestração | Não definida | ADK no Capstone; LangGraph no Módulo 4 | Opcional; começar com fluxo simples e adotar um framework só se houver necessidade |
| Interface | React, TypeScript e Tailwind (escolha de Julia) | Angular, citado explicitamente na Unidade 4 do Capstone | **Definido:** React; desvio consciente da ementa |
| Banco | PostgreSQL | Postgres no primeiro RAG; banco vetorial no Capstone | Avaliar pgvector para manter um único banco |
| Implantação | Docker Compose | CI/CD e implantação | Manter os dois |
| Avaliação | Conjuntos de referência, regressões e avaliação independente | Métricas de agentes e de fine-tuning, sem suíte dedicada | Manter o briefing; é um diferencial do portfólio |
| Ordem | Validar antes de desenvolver | Construir para entregar o Capstone | **Definido:** projeto de portfólio; a venda só avança após um teste de compra real |
| Ordem do roteiro | Não definida | RAG avançado na Entrega 2 | **Definido em 01/12/2026:** fatia vertical primeiro; RAG avançado depois da Entrega 3 |

## 4. Ambiente

Conferido em 04/11/2026:

| Ferramenta | Situação |
|---|---|
| Node 26.13.0 e npm 11.20.0 | Instalados |
| Docker | Não será instalado localmente, para poupar memória; o Compose roda no GitHub Actions (ver [provedores e ambiente](03-provedores-e-ambiente.md)) |
| Cliente PostgreSQL (`psql`) | Não instalado; dispensável, o banco fica no Neon |
| Python | 3.12 instalado, além do 3.9 padrão; usar o 3.12, pois o FastMCP 4.1.6 exige 3.10 ou superior |

O projeto fica em pasta do OneDrive. Ao usar Docker, os dados do banco devem ficar em volume nomeado, fora da pasta sincronizada.

## 5. Decisões pendentes

Nenhuma decisão pendente neste plano; o andamento fica na [gestão do projeto](04-gestao-do-projeto.md).

**Definido em 04/11/2026, relação com o negócio:** o projeto é portfólio, com dados fictícios. A venda só avança após um teste de compra real, e o desenvolvimento não conta como validação comercial.

**Definido em 04/11/2026, forma de trabalho:** Claude escreve o código de Python e RAG e explica. Para manter o objetivo de aprendizado, cada passo do roteiro de RAG termina com:

- explicação do que foi feito, por que e quais alternativas foram descartadas;
- anotação em `docs/aprendizados/`, escrita em linguagem simples, com conceito, decisão e resultado das métricas;
- um experimento que Julia roda sozinha, como mudar um parâmetro e comparar as métricas.

## 6. Observações sobre a ementa

- A Unidade 1 do Módulo 9, "Quando fazer fine-tuning", repete os tópicos da Unidade 5 do Módulo 8. Parece erro de edição; o conteúdo real dessa unidade não está claro.
- A ementa não traz prazos, carga horária nem critérios detalhados, além dos fatores gerais da avaliação final: complexidade, funcionalidade, qualidade do código, apresentação e defesa.
