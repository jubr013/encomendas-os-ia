from contextlib import contextmanager
from datetime import date

import pytest

from encomendas_os import avaliacao
from encomendas_os.busca import Resultado


@pytest.mark.parametrize(
    ("acertos", "total", "k", "esperado"),
    [
        ([None, 0, None, 1, None], 2, 1, 0.0),
        ([None, 0, None, 1, None], 2, 3, 0.5),
        ([None, 0, None, 1, None], 2, 5, 1.0),
        # A mesma resposta encontrada duas vezes conta uma vez só.
        ([0, 0, None], 2, 3, 0.5),
        ([0], 1, 1, 1.0),
    ],
)
def test_recall_em_k_conta_respostas_distintas_nos_k_primeiros(acertos, total, k, esperado):
    assert avaliacao.recall_em_k(acertos, total, k) == esperado


@pytest.mark.parametrize(
    ("acertos", "esperado"),
    [
        ([0, None, None], 1.0),
        ([None, None, 1], 1 / 3),
        ([None] * 5, 0.0),
        # Acerto só na sexta posição fica fora do limite de 5.
        ([None] * 5 + [0], 0.0),
    ],
)
def test_reciproca_usa_a_posicao_do_primeiro_acerto_ate_5(acertos, esperado):
    assert avaliacao.reciproca(acertos) == pytest.approx(esperado)


def test_marcar_acertos_exige_mesma_origem_e_o_texto_do_gabarito():
    relevantes = [
        {"origem": "politicas.md", "contem": "## Prazos"},
        {"origem": "cardapio.md", "contem": "## Doces"},
    ]
    resultados = [
        Resultado("tabela_precos.md", 0, "## Prazos de outro arquivo", 0.1),
        Resultado("cardapio.md", 3, "## Doces de festa", 0.2),
        Resultado("politicas.md", 1, "## Prazos mínimos", 0.3),
        Resultado("politicas.md", 2, "## Entrega", 0.4),
    ]

    assert avaliacao.marcar_acertos(resultados, relevantes) == [None, 1, 0, None]


def referencia_de_teste():
    return [
        {
            "id": "R01",
            "pergunta": "prazo?",
            "tipo": "direta",
            "relevantes": [{"origem": "politicas.md", "contem": "## Prazos"}],
        },
        {
            "id": "R02",
            "pergunta": "docinho?",
            "tipo": "sinonimo",
            "relevantes": [
                {"origem": "cardapio.md", "contem": "## Doces"},
                {"origem": "politicas.md", "contem": "## Pedido mínimo"},
            ],
        },
    ]


def buscar_de_teste(chamadas):
    respostas = {
        "prazo?": [Resultado("politicas.md", 1, "## Prazos mínimos", 0.1)],
        "docinho?": [
            Resultado("politicas.md", 0, "## Funcionamento", 0.1),
            Resultado("politicas.md", 2, "## Pedido mínimo", 0.2),
            Resultado("politicas.md", 3, "## Entrega", 0.3),
            Resultado("cardapio.md", 3, "## Doces de festa", 0.4),
        ],
    }

    def buscar(pergunta, k):
        chamadas.append((pergunta, k))
        return respostas[pergunta]

    return buscar


def test_medir_busca_cada_pergunta_uma_vez_e_calcula_as_medias():
    chamadas = []

    medicao = avaliacao.medir(referencia_de_teste(), buscar_de_teste(chamadas))

    assert chamadas == [("prazo?", 5), ("docinho?", 5)]
    assert medicao.primeiros_acertos == {"R01": 1, "R02": 2}
    # R01: recall 1, 1, 1 e recíproca 1. R02: recall 0, 0,5, 1 e recíproca 1/2.
    assert medicao.medias["Geral"] == pytest.approx(
        {"perguntas": 2, "recall@1": 0.5, "recall@3": 0.75, "recall@5": 1.0, "MRR": 0.75}
    )
    assert medicao.medias["sinonimo"] == pytest.approx(
        {"perguntas": 1, "recall@1": 0.0, "recall@3": 0.5, "recall@5": 1.0, "MRR": 0.5}
    )
    assert list(medicao.medias) == ["Geral", "direta", "sinonimo"]


def test_pergunta_sem_acerto_fica_com_primeiro_acerto_vazio():
    referencia = referencia_de_teste()[:1]

    medicao = avaliacao.medir(referencia, lambda pergunta, k: [])

    assert medicao.primeiros_acertos == {"R01": None}
    assert medicao.medias["Geral"]["MRR"] == 0.0


def test_relatorio_registra_parametros_medias_e_cada_pergunta():
    referencia = referencia_de_teste()
    medicao = avaliacao.medir(referencia, buscar_de_teste([]))

    relatorio = avaliacao.gerar_relatorio(referencia, medicao, date(2026, 12, 1))

    assert "- **Data:** 01/12/2026\n" in relatorio
    assert "- **Modelo de embeddings:** `gemini-embedding-2`\n" in relatorio
    assert "- **Dimensão:** 768\n" in relatorio
    divisao = "uma seção `##` por trecho no Markdown; uma linha por trecho no JSONL"
    assert f"- **Divisão:** {divisao}\n" in relatorio
    assert "- **Perguntas:** 2\n" in relatorio
    assert "| Geral | 2 | 0.500 | 0.750 | 1.000 | 0.750 |\n" in relatorio
    assert "| direta | 1 | 1.000 | 1.000 | 1.000 | 1.000 |\n" in relatorio
    assert "| sinonimo | 1 | 0.000 | 0.500 | 1.000 | 0.500 |\n" in relatorio
    assert "| R01 | direta | prazo? | 1 |\n" in relatorio
    assert "| R02 | sinonimo | docinho? | 2 |\n" in relatorio


def test_relatorio_marca_pergunta_sem_acerto_como_nenhum():
    referencia = referencia_de_teste()[:1]
    medicao = avaliacao.medir(referencia, lambda pergunta, k: [])

    relatorio = avaliacao.gerar_relatorio(referencia, medicao, date(2026, 12, 1))

    assert "| R01 | direta | prazo? | nenhum |\n" in relatorio


def test_comando_usa_a_conexao_pooled_grava_o_relatorio_e_imprime_as_medias(
    monkeypatch, capsys, tmp_path
):
    conexoes = []
    provedor = object()

    @contextmanager
    def conectar_falso(direta=False):
        conexoes.append(direta)
        yield "conexao"

    def buscar_falso(conexao, provedor_recebido, pergunta, k):
        assert (conexao, provedor_recebido) == ("conexao", provedor)
        return []

    monkeypatch.setattr(avaliacao.banco, "conectar", conectar_falso)
    monkeypatch.setattr(avaliacao, "Gemini", lambda: provedor)
    monkeypatch.setattr(avaliacao, "buscar", buscar_falso)
    saida = tmp_path / "busca.md"

    avaliacao.main(saida, date(2026, 12, 1))

    assert conexoes == [False]
    referencia = avaliacao.carregar_referencia()
    medicao = avaliacao.medir(referencia, lambda pergunta, k: [])
    assert saida.read_text(encoding="utf-8") == avaliacao.gerar_relatorio(
        referencia, medicao, date(2026, 12, 1)
    )
    assert capsys.readouterr().out == (
        f"Geral ({len(referencia)} perguntas): recall@1 0.000, recall@3 0.000, "
        f"recall@5 0.000, MRR 0.000\nRelatório gravado em {saida}\n"
    )


def test_relatorio_padrao_fica_em_docs_avaliacoes():
    raiz = avaliacao.REFERENCIA.parents[2]
    assert avaliacao.RELATORIO == raiz / "docs" / "avaliacoes" / "busca.md"
