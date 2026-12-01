"""Indexa os documentos da confeitaria: divide em trechos, gera vetores e grava no banco."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

PASTA_DADOS = Path(__file__).parents[2] / "data" / "confeitaria_ficticia"
ARQUIVOS = ["cardapio.md", "tabela_precos.md", "politicas.md", "pedidos_anteriores.jsonl"]


@dataclass(frozen=True)
class Documento:
    origem: str
    titulo: str
    conteudo: str
    hash: str
    trechos: list[str]


def dividir_markdown(texto: str) -> list[str]:
    """Um trecho por seção ##, mais a introdução antes da primeira seção."""
    blocos, atual = [], []
    titulo_removido = False
    for linha in texto.split("\n"):
        if linha.startswith("# ") and not titulo_removido:
            titulo_removido = True
            continue
        if linha.startswith("## "):
            blocos.append(atual)
            atual = []
        atual.append(linha)
    blocos.append(atual)

    trechos = []
    for bloco in blocos:
        corpo = bloco[1:] if bloco and bloco[0].startswith("## ") else bloco
        if "\n".join(corpo).strip():
            trechos.append("\n".join(bloco).strip())
    return trechos


def dividir_jsonl(texto: str) -> list[str]:
    return [linha.strip() for linha in texto.split("\n") if linha.strip()]


def extrair_titulo(texto: str, nome_do_arquivo: str) -> str:
    for linha in texto.split("\n"):
        if linha.startswith("# "):
            return linha[2:].strip()
    return nome_do_arquivo


def ler_documento(caminho: Path) -> Documento:
    # Normaliza as quebras para o hash não mudar entre Windows e Linux.
    texto = caminho.read_bytes().decode("utf-8").replace("\r\n", "\n")
    dividir = dividir_jsonl if caminho.suffix == ".jsonl" else dividir_markdown
    return Documento(
        origem=caminho.name,
        titulo=extrair_titulo(texto, caminho.name),
        conteudo=texto,
        hash=hashlib.sha256(texto.encode("utf-8")).hexdigest(),
        trechos=dividir(texto),
    )
