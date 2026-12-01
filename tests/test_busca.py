import math
import os
import re
from contextlib import contextmanager
from types import SimpleNamespace

import pytest
from dotenv import load_dotenv

from encomendas_os import busca
from encomendas_os.busca import Resultado

load_dotenv()
sem_banco = pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"),
    reason="Requer as URLs do banco no .env.",
)


def vetor(*inicio):
    """Vetor de 768 posições que começa com os valores dados e segue com zeros."""
    return list(inicio) + [0.0] * (768 - len(inicio))


class ProvedorFalso:
    def __init__(self, vetor_da_pergunta=None):
        self.chamadas = []
        self._vetor = vetor_da_pergunta or vetor(1.0)

    def gerar_embeddings(self, textos, uso, dimensao=3072, titulo=None):
        self.chamadas.append({"textos": textos, "uso": uso, "dimensao": dimensao, "titulo": titulo})
        return [self._vetor for _ in textos]


def gravar(conexao, origem, hash_, trechos):
    """Grava um documento com trechos dados como (conteúdo, vetor)."""
    documento_id = conexao.execute(
        """
        INSERT INTO documentos (origem, titulo, conteudo, hash)
        VALUES (%s, 'Título', 'Texto', %s) RETURNING id
        """,
        (origem, hash_),
    ).fetchone()[0]
    for ordem, (conteudo, valores) in enumerate(trechos):
        conexao.execute(
            """
            INSERT INTO trechos (documento_id, ordem, conteudo, embedding)
            VALUES (%s, %s, %s, %s)
            """,
            (documento_id, ordem, conteudo, str(valores)),
        )


@sem_banco
def test_busca_devolve_os_k_mais_proximos_em_ordem_de_distancia(esquema):
    gravar(
        esquema,
        "politicas.md",
        "p1",
        [("longe", vetor(0.0, 1.0)), ("igual", vetor(1.0)), ("perto", vetor(0.6, 0.8))],
    )
    provedor = ProvedorFalso()

    resultados = busca.buscar(esquema, provedor, "qual o prazo?", k=2)

    assert [(r.origem, r.ordem, r.conteudo) for r in resultados] == [
        ("politicas.md", 1, "igual"),
        ("politicas.md", 2, "perto"),
    ]
    # Distância de cosseno = 1 - cosseno: 0 para a mesma direção, 0,4 para cosseno 0,6.
    assert math.isclose(resultados[0].distancia, 0.0, abs_tol=1e-6)
    assert math.isclose(resultados[1].distancia, 0.4, abs_tol=1e-6)
    assert provedor.chamadas == [
        {"textos": ["qual o prazo?"], "uso": "consulta", "dimensao": 768, "titulo": None}
    ]


@sem_banco
def test_busca_sem_k_devolve_cinco_trechos(esquema):
    gravar(esquema, "cardapio.md", "c1", [(f"trecho {i}", vetor(1.0, i)) for i in range(6)])

    assert len(busca.buscar(esquema, ProvedorFalso(), "bolo")) == 5


@sem_banco
def test_k_maior_que_o_total_devolve_todos_os_trechos(esquema):
    gravar(esquema, "cardapio.md", "c1", [("a", vetor(1.0)), ("b", vetor(0.0, 1.0))])

    assert len(busca.buscar(esquema, ProvedorFalso(), "bolo", k=10)) == 2


@sem_banco
def test_busca_ignora_versoes_antigas(esquema):
    gravar(esquema, "politicas.md", "v1", [("prazo antigo", vetor(1.0))])
    gravar(esquema, "politicas.md", "v2", [("prazo novo", vetor(0.0, 1.0))])

    resultados = busca.buscar(esquema, ProvedorFalso(), "prazo")

    assert [r.conteudo for r in resultados] == ["prazo novo"]


@sem_banco
def test_banco_sem_trechos_devolve_lista_vazia(esquema):
    assert busca.buscar(esquema, ProvedorFalso(), "bolo") == []


@pytest.mark.parametrize(
    ("pergunta", "k", "mensagem"),
    [
        ("bolo", 0, "k deve ser pelo menos 1."),
        ("", 5, "Escreva uma pergunta."),
        ("   ", 5, "Escreva uma pergunta."),
    ],
)
def test_entrada_invalida_e_recusada_sem_chamar_o_provedor(pergunta, k, mensagem):
    provedor = ProvedorFalso()

    with pytest.raises(ValueError, match=f"^{re.escape(mensagem)}$"):
        busca.buscar(None, provedor, pergunta, k)

    assert provedor.chamadas == []


def test_pergunta_vira_um_vetor_de_consulta_sem_titulo():
    resposta = SimpleNamespace(fetchall=lambda: [])
    conexao = SimpleNamespace(execute=lambda consulta, parametros: resposta)
    provedor = ProvedorFalso()

    busca.buscar(conexao, provedor, "qual o prazo?", k=3)

    assert provedor.chamadas == [
        {"textos": ["qual o prazo?"], "uso": "consulta", "dimensao": 768, "titulo": None}
    ]


@pytest.fixture
def comando(monkeypatch):
    """Troca banco, provedor e busca por dublês e guarda o que o comando pediu."""
    registro = SimpleNamespace(conexoes=[], buscas=[], resultados=[])
    provedor = object()

    @contextmanager
    def conectar_falso(direta=False):
        registro.conexoes.append(direta)
        yield "conexao"

    def buscar_falso(conexao, provedor_recebido, pergunta, k):
        assert (conexao, provedor_recebido) == ("conexao", provedor)
        registro.buscas.append((pergunta, k))
        return registro.resultados

    monkeypatch.setattr(busca.banco, "conectar", conectar_falso)
    monkeypatch.setattr(busca, "Gemini", lambda: provedor)
    monkeypatch.setattr(busca, "buscar", buscar_falso)
    return registro


def test_comando_usa_a_conexao_pooled_e_mostra_cada_trecho(comando, capsys):
    comando.resultados = [
        Resultado("politicas.md", 1, "## Prazos\n\n5 dias.", 0.12345),
        Resultado("cardapio.md", 0, "Bolos", 0.5),
    ]

    codigo = busca.main(["qual o prazo?", "--k", "2"])

    assert codigo == 0
    assert comando.conexoes == [False]
    assert comando.buscas == [("qual o prazo?", 2)]
    assert capsys.readouterr().out == (
        "1. politicas.md, trecho 1 (distância 0.1235)\n"
        "   ## Prazos\n"
        "   \n"
        "   5 dias.\n"
        "2. cardapio.md, trecho 0 (distância 0.5000)\n"
        "   Bolos\n"
    )


def test_comando_sem_k_pede_cinco(comando):
    comando.resultados = [Resultado("cardapio.md", 0, "Bolos", 0.5)]
    busca.main(["bolo"])
    assert comando.buscas == [("bolo", 5)]


def test_comando_sem_trechos_avisa_e_termina_com_codigo_1(comando, capsys):
    assert busca.main(["bolo"]) == 1
    assert capsys.readouterr().out == (
        "Nenhum trecho indexado. Rode python -m encomendas_os.indexacao.\n"
    )


@pytest.mark.parametrize(
    ("argumentos", "mensagem"),
    [(["   "], "Escreva uma pergunta.\n"), (["bolo", "--k", "0"], "k deve ser pelo menos 1.\n")],
)
def test_comando_com_entrada_invalida_avisa_sem_abrir_conexao(
    comando, capsys, argumentos, mensagem
):
    assert busca.main(argumentos) == 2
    assert comando.conexoes == []
    capturado = capsys.readouterr()
    assert (capturado.out, capturado.err) == ("", mensagem)
