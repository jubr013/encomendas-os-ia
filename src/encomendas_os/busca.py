"""Busca os trechos mais próximos de uma pergunta, pela distância de cosseno."""

import argparse
import sys
from dataclasses import dataclass

import psycopg

from encomendas_os import banco
from encomendas_os.indexacao import DIMENSAO
from encomendas_os.provedores import Gemini, Provedor

K_PADRAO = 5


@dataclass(frozen=True)
class Resultado:
    origem: str
    ordem: int
    conteudo: str
    distancia: float


def validar_entrada(pergunta: str, k: int) -> None:
    if not pergunta.strip():
        raise ValueError("Escreva uma pergunta.")
    if k < 1:
        raise ValueError("k deve ser pelo menos 1.")


def buscar(
    conexao: psycopg.Connection, provedor: Provedor, pergunta: str, k: int = K_PADRAO
) -> list[Resultado]:
    validar_entrada(pergunta, k)
    [vetor] = provedor.gerar_embeddings([pergunta], "consulta", DIMENSAO)
    # <=> é a distância de cosseno do pgvector: 0 para a mesma direção, até 2 para a oposta.
    # O operador e o tipo vêm qualificados porque a extensão fica no esquema public.
    linhas = conexao.execute(
        """
        SELECT origem, ordem, conteudo, embedding OPERATOR(public.<=>) %s::public.vector
        FROM trechos_vigentes
        ORDER BY 4
        LIMIT %s
        """,
        (str(vetor), k),
    ).fetchall()
    return [Resultado(*linha) for linha in linhas]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Busca os trechos mais próximos de uma pergunta.")
    parser.add_argument("pergunta")
    parser.add_argument(
        "--k", type=int, default=K_PADRAO, help=f"quantos trechos mostrar (padrão: {K_PADRAO})"
    )
    argumentos = parser.parse_args(argv)
    # Entrada inválida para aqui, antes de abrir a conexão ou chamar o Gemini.
    try:
        validar_entrada(argumentos.pergunta, argumentos.k)
    except ValueError as erro:
        print(erro, file=sys.stderr)
        return 2

    # Uso normal da aplicação: conexão pooled.
    with banco.conectar() as conexao:
        resultados = buscar(conexao, Gemini(), argumentos.pergunta, argumentos.k)
    if not resultados:
        print("Nenhum trecho indexado. Rode python -m encomendas_os.indexacao.")
        return 1
    for posicao, resultado in enumerate(resultados, 1):
        print(
            f"{posicao}. {resultado.origem}, trecho {resultado.ordem} "
            f"(distância {resultado.distancia:.4f})"
        )
        for linha in resultado.conteudo.split("\n"):
            print(f"   {linha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
