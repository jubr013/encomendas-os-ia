import math
import os
from types import SimpleNamespace

import pytest
from dotenv import load_dotenv
from google.genai import errors

from encomendas_os import provedores
from encomendas_os.provedores import ErroDoProvedor, Gemini

load_dotenv()
sem_chave = pytest.mark.skipif(
    not os.environ.get("GEMINI_API_KEY"),
    reason="Requer GEMINI_API_KEY no .env; o CI não chama a API real.",
)
CHAVE = "chave-ficticia-123"


class ClienteFalso:
    """Imita o cliente do google-genai e guarda o que recebeu, sem chamar a API."""

    def __init__(self, vetores=None, texto="resposta", erro=None):
        self.chamadas = []
        self._vetores = vetores
        self._texto = texto
        self._erro = erro
        self.models = self

    def embed_content(self, **argumentos):
        self.chamadas.append(argumentos)
        if self._erro:
            raise self._erro
        quantidade = len(argumentos["contents"])
        vetores = self._vetores if self._vetores is not None else [[0.1, 0.2]] * quantidade
        return SimpleNamespace(embeddings=[SimpleNamespace(values=v) for v in vetores])

    def generate_content(self, **argumentos):
        self.chamadas.append(argumentos)
        if self._erro:
            raise self._erro
        return SimpleNamespace(text=self._texto)


def erro_da_api(codigo, mensagem, status):
    return errors.ClientError(
        codigo, {"error": {"code": codigo, "message": mensagem, "status": status}}
    )


@pytest.fixture
def sem_ambiente(monkeypatch):
    monkeypatch.setattr(provedores, "load_dotenv", lambda: None)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    return monkeypatch


@pytest.mark.parametrize("valor", [None, ""])
def test_obter_chave_ausente_ou_vazia_cita_a_variavel(sem_ambiente, valor):
    if valor is not None:
        sem_ambiente.setenv("GEMINI_API_KEY", valor)
    with pytest.raises(RuntimeError, match="Defina GEMINI_API_KEY no"):
        provedores.obter_chave()


def test_obter_chave_le_a_variavel(sem_ambiente):
    sem_ambiente.setenv("GEMINI_API_KEY", CHAVE)
    assert provedores.obter_chave() == CHAVE


@pytest.mark.parametrize(
    ("uso", "esperado"),
    [
        ("consulta", "task: search result | query: bolo de cenoura"),
        ("documento", "title: none | text: bolo de cenoura"),
    ],
)
def test_preparar_texto_usa_o_formato_oficial(uso, esperado):
    assert provedores.preparar_texto("bolo de cenoura", uso) == esperado


def test_embeddings_mandam_um_content_por_texto_com_modelo_e_dimensao():
    cliente = ClienteFalso()

    vetores = Gemini(CHAVE, cliente).gerar_embeddings(["bolo", "torta"], "documento", 768)

    assert vetores == [[0.1, 0.2], [0.1, 0.2]]
    [chamada] = cliente.chamadas
    assert chamada["model"] == "gemini-embedding-2"
    assert chamada["config"].output_dimensionality == 768
    textos = [conteudo.parts[0].text for conteudo in chamada["contents"]]
    assert textos == ["title: none | text: bolo", "title: none | text: torta"]


def test_preparar_texto_de_documento_usa_o_titulo():
    esperado = "title: Cardápio | text: bolo de cenoura"
    assert provedores.preparar_texto("bolo de cenoura", "documento", "Cardápio") == esperado


def test_embeddings_de_documento_mandam_o_titulo_em_cada_texto():
    cliente = ClienteFalso()

    Gemini(CHAVE, cliente).gerar_embeddings(["bolo", "torta"], "documento", 768, titulo="Cardápio")

    textos = [conteudo.parts[0].text for conteudo in cliente.chamadas[0]["contents"]]
    assert textos == ["title: Cardápio | text: bolo", "title: Cardápio | text: torta"]


def test_embeddings_usam_a_dimensao_padrao_do_modelo():
    cliente = ClienteFalso()
    Gemini(CHAVE, cliente).gerar_embeddings(["bolo"], "consulta")
    assert cliente.chamadas[0]["config"].output_dimensionality == 3072


def test_embeddings_de_lista_vazia_nao_chamam_a_api():
    cliente = ClienteFalso()
    assert Gemini(CHAVE, cliente).gerar_embeddings([], "consulta") == []
    assert cliente.chamadas == []


def test_vetor_agregado_e_recusado():
    cliente = ClienteFalso(vetores=[[0.1, 0.2]])
    with pytest.raises(ErroDoProvedor, match="1 vetores para 2 textos"):
        Gemini(CHAVE, cliente).gerar_embeddings(["bolo", "torta"], "documento")


def test_texto_usa_o_modelo_de_texto():
    cliente = ClienteFalso(texto="Orçamento pronto.")
    assert Gemini(CHAVE, cliente).gerar_texto("Resuma o pedido.") == "Orçamento pronto."
    assert cliente.chamadas[0]["model"] == "gemini-3.1-flash-lite"


@pytest.mark.parametrize("metodo", ["texto", "embeddings"])
def test_cota_esgotada_gera_erro_claro_sem_a_chave(metodo):
    erro = erro_da_api(429, f"Quota exceeded for key {CHAVE}", "RESOURCE_EXHAUSTED")
    gemini = Gemini(CHAVE, ClienteFalso(erro=erro))

    with pytest.raises(ErroDoProvedor, match="Limite de cota do Gemini") as capturado:
        if metodo == "texto":
            gemini.gerar_texto("Resuma o pedido.")
        else:
            gemini.gerar_embeddings(["bolo"], "consulta")

    assert CHAVE not in str(capturado.value)
    assert capturado.value.__cause__ is None
    assert capturado.value.__suppress_context__


def test_outra_falha_cita_o_codigo_e_esconde_a_chave():
    erro = erro_da_api(400, f"API key not valid: {CHAVE}", "INVALID_ARGUMENT")

    with pytest.raises(ErroDoProvedor, match=r"código 400") as capturado:
        Gemini(CHAVE, ClienteFalso(erro=erro)).gerar_texto("Resuma o pedido.")

    assert CHAVE not in str(capturado.value)
    assert "***" in str(capturado.value)


@sem_chave
def test_gemini_real_gera_texto():
    assert Gemini().gerar_texto("Responda só com a palavra: bolo").strip()


@sem_chave
def test_gemini_real_gera_um_vetor_normalizado_por_texto():
    vetores = Gemini().gerar_embeddings(["Bolo de cenoura", "Torta de limão"], "documento", 768)

    assert [len(vetor) for vetor in vetores] == [768, 768]
    vetor = vetores[0]
    # Com dimensão reduzida, o próprio modelo normaliza: o comprimento do vetor fica perto de 1.
    assert math.isclose(math.sqrt(sum(valor * valor for valor in vetor)), 1, abs_tol=1e-3)
