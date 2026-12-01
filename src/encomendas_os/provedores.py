"""Provedores de modelos: texto e embeddings atrás de uma interface pequena."""

import os
from contextlib import contextmanager
from typing import Literal, Protocol

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

MODELO_DE_TEXTO = "gemini-3.1-flash-lite"
MODELO_DE_EMBEDDINGS = "gemini-embedding-2"
# Padrão do modelo; aceita de 128 a 3072. Fonte: https://ai.google.dev/gemini-api/docs/embeddings
DIMENSAO_PADRAO = 3072

Uso = Literal["consulta", "documento"]


class ErroDoProvedor(RuntimeError):
    """Falha ao chamar o provedor, com a mensagem já sem a chave."""


class Provedor(Protocol):
    def gerar_texto(self, prompt: str) -> str: ...

    def gerar_embeddings(
        self,
        textos: list[str],
        uso: Uso,
        dimensao: int = DIMENSAO_PADRAO,
        titulo: str | None = None,
    ) -> list[list[float]]: ...


def obter_chave() -> str:
    load_dotenv()
    chave = os.environ.get("GEMINI_API_KEY")
    if not chave:
        raise RuntimeError("Defina GEMINI_API_KEY no arquivo .env.")
    return chave


def preparar_texto(texto: str, uso: Uso, titulo: str | None = None) -> str:
    # O gemini-embedding-2 não tem campo de tarefa: ela vai escrita no próprio texto.
    if uso == "consulta":
        return f"task: search result | query: {texto}"
    return f"title: {titulo or 'none'} | text: {texto}"


class Gemini:
    def __init__(self, chave: str | None = None, cliente=None):
        self._chave = chave or obter_chave()
        self._cliente = cliente or genai.Client(api_key=self._chave)

    def gerar_texto(self, prompt: str) -> str:
        with self._traduzir_erros():
            resposta = self._cliente.models.generate_content(
                model=MODELO_DE_TEXTO, contents=prompt
            )
        return resposta.text

    def gerar_embeddings(
        self,
        textos: list[str],
        uso: Uso,
        dimensao: int = DIMENSAO_PADRAO,
        titulo: str | None = None,
    ) -> list[list[float]]:
        if not textos:
            return []
        # Cada texto vai em um Content próprio: uma lista de textos soltos viraria um vetor só.
        conteudos = [
            types.Content(parts=[types.Part.from_text(text=preparar_texto(texto, uso, titulo))])
            for texto in textos
        ]
        with self._traduzir_erros():
            resposta = self._cliente.models.embed_content(
                model=MODELO_DE_EMBEDDINGS,
                contents=conteudos,
                config=types.EmbedContentConfig(output_dimensionality=dimensao),
            )
        vetores = [embedding.values for embedding in resposta.embeddings]
        if len(vetores) != len(textos):
            raise ErroDoProvedor(
                f"O Gemini devolveu {len(vetores)} vetores para {len(textos)} textos."
            )
        return vetores

    @contextmanager
    def _traduzir_erros(self):
        try:
            yield
        except errors.APIError as erro:
            if erro.code == 429:
                mensagem = "Limite de cota do Gemini atingido. Aguarde e tente de novo."
            else:
                mensagem = f"Falha no Gemini (código {erro.code}): {erro.message}"
            # from None: o erro original pode carregar detalhes da requisição.
            raise ErroDoProvedor(mensagem.replace(self._chave, "***")) from None
