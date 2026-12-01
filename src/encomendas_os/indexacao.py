"""Indexa os documentos da confeitaria: divide em trechos, gera vetores e grava no banco."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

import psycopg

from encomendas_os import banco
from encomendas_os.provedores import Gemini, Provedor

PASTA_DADOS = Path(__file__).parents[2] / "data" / "confeitaria_ficticia"
ARQUIVOS = ["cardapio.md", "tabela_precos.md", "politicas.md", "pedidos_anteriores.jsonl"]
# Tamanho decidido por Julia em 01/12/2026; precisa bater com a migração 0003.
DIMENSAO = 768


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


def indexar_documento(
    conexao: psycopg.Connection, provedor: Provedor, documento: Documento
) -> int | None:
    """Grava o documento e devolve quantos trechos entraram, ou None se nada mudou."""
    vigente = conexao.execute(
        "SELECT hash FROM documentos WHERE origem = %s ORDER BY id DESC LIMIT 1",
        (documento.origem,),
    ).fetchone()
    if vigente and vigente[0] == documento.hash:
        return None

    # Os vetores vêm antes da transação, para não segurá-la aberta durante a chamada à API.
    vetores = provedor.gerar_embeddings(
        documento.trechos, "documento", DIMENSAO, titulo=documento.titulo
    )
    with conexao.transaction():
        # Volta a um conteúdo antigo: a versão dele sai e entra de novo como a mais recente.
        conexao.execute(
            "DELETE FROM documentos WHERE origem = %s AND hash = %s",
            (documento.origem, documento.hash),
        )
        documento_id = conexao.execute(
            """
            INSERT INTO documentos (origem, titulo, conteudo, hash)
            VALUES (%s, %s, %s, %s) RETURNING id
            """,
            (documento.origem, documento.titulo, documento.conteudo, documento.hash),
        ).fetchone()[0]
        # strict=True: se faltar vetor, o erro desfaz a transação inteira.
        for ordem, (trecho, vetor) in enumerate(zip(documento.trechos, vetores, strict=True)):
            conexao.execute(
                """
                INSERT INTO trechos (documento_id, ordem, conteudo, embedding)
                VALUES (%s, %s, %s, %s)
                """,
                (documento_id, ordem, trecho, str(vetor)),
            )
    return len(documento.trechos)


def indexar(
    conexao: psycopg.Connection,
    provedor: Provedor,
    pasta: Path = PASTA_DADOS,
    arquivos: list[str] = ARQUIVOS,
) -> list[tuple[str, int | None]]:
    """Indexa cada arquivo; os já gravados permanecem se um dos seguintes falhar."""
    resultados = []
    for nome in arquivos:
        try:
            documento = ler_documento(pasta / nome)
            resultados.append((nome, indexar_documento(conexao, provedor, documento)))
        except (RuntimeError, ValueError, OSError, psycopg.Error) as erro:
            raise RuntimeError(f"Falha ao indexar {nome}.") from erro
    return resultados


def main() -> None:
    # Uso normal da aplicação: conexão pooled. Com autocommit, cada arquivo confirma sozinho.
    with banco.conectar() as conexao:
        conexao.autocommit = True
        resultados = indexar(conexao, Gemini())
    for nome, quantidade in resultados:
        if quantidade is None:
            print(f"{nome}: sem mudanças")
        else:
            print(f"{nome}: {quantidade} trechos indexados")


if __name__ == "__main__":
    main()
