"""Mede a busca com recall@k e MRR sobre o conjunto de referência e grava um relatório."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from encomendas_os import banco
from encomendas_os.busca import Resultado, buscar
from encomendas_os.indexacao import DIMENSAO, PASTA_DADOS
from encomendas_os.provedores import MODELO_DE_EMBEDDINGS, Gemini

REFERENCIA = PASTA_DADOS / "referencia_busca.jsonl"
RELATORIO = Path(__file__).parents[2] / "docs" / "avaliacoes" / "busca.md"
KS = (1, 3, 5)
K_MAXIMO = max(KS)
METRICAS = [f"recall@{k}" for k in KS] + ["MRR"]


@dataclass(frozen=True)
class Medicao:
    primeiros_acertos: dict[str, int | None]
    medias: dict[str, dict[str, float]]


def carregar_referencia() -> list[dict]:
    return [json.loads(linha) for linha in REFERENCIA.read_text(encoding="utf-8").splitlines()]


def marcar_acertos(resultados: list[Resultado], relevantes: list[dict]) -> list[int | None]:
    """Para cada resultado, o índice da resposta relevante que ele contém, ou None."""
    acertos = []
    for resultado in resultados:
        indices = [
            indice
            for indice, relevante in enumerate(relevantes)
            if resultado.origem == relevante["origem"] and relevante["contem"] in resultado.conteudo
        ]
        acertos.append(indices[0] if indices else None)
    return acertos


def recall_em_k(acertos: list[int | None], total_relevantes: int, k: int) -> float:
    # set: a mesma resposta encontrada duas vezes conta uma vez só.
    encontradas = {acerto for acerto in acertos[:k] if acerto is not None}
    return len(encontradas) / total_relevantes


def reciproca(acertos: list[int | None]) -> float:
    for posicao, acerto in enumerate(acertos[:K_MAXIMO], 1):
        if acerto is not None:
            return 1 / posicao
    return 0.0


def medir(
    referencia: list[dict], buscar_pergunta: Callable[[str, int], list[Resultado]]
) -> Medicao:
    primeiros_acertos = {}
    valores_por_grupo: dict[str, list[dict[str, float]]] = {"Geral": []}
    for item in referencia:
        acertos = marcar_acertos(buscar_pergunta(item["pergunta"], K_MAXIMO), item["relevantes"])
        total = len(item["relevantes"])
        valores = {f"recall@{k}": recall_em_k(acertos, total, k) for k in KS}
        valores["MRR"] = reciproca(acertos)
        primeiro = next((p for p, a in enumerate(acertos[:K_MAXIMO], 1) if a is not None), None)
        primeiros_acertos[item["id"]] = primeiro
        valores_por_grupo["Geral"].append(valores)
        valores_por_grupo.setdefault(item["tipo"], []).append(valores)

    grupos = ["Geral"] + sorted(grupo for grupo in valores_por_grupo if grupo != "Geral")
    medias = {}
    for grupo in grupos:
        lista = valores_por_grupo[grupo]
        medias[grupo] = {"perguntas": len(lista)}
        for metrica in METRICAS:
            medias[grupo][metrica] = sum(valores[metrica] for valores in lista) / len(lista)
    return Medicao(primeiros_acertos, medias)


def gerar_relatorio(referencia: list[dict], medicao: Medicao, hoje: date) -> str:
    linhas = [
        "# Avaliação da busca",
        "",
        f"- **Data:** {hoje:%d/%m/%Y}",
        f"- **Modelo de embeddings:** `{MODELO_DE_EMBEDDINGS}`",
        f"- **Dimensão:** {DIMENSAO}",
        "- **Divisão:** uma seção `##` por trecho no Markdown; uma linha por trecho no JSONL",
        f"- **Perguntas:** {len(referencia)}",
        f"- **MRR:** conta só os {K_MAXIMO} primeiros resultados",
        "",
        "## Médias",
        "",
        "| Grupo | Perguntas | " + " | ".join(METRICAS) + " |",
        "|---|---:|" + "---:|" * len(METRICAS),
    ]
    for grupo, valores in medicao.medias.items():
        numeros = " | ".join(f"{valores[metrica]:.3f}" for metrica in METRICAS)
        linhas.append(f"| {grupo} | {valores['perguntas']} | {numeros} |")
    linhas += [
        "",
        "## Por pergunta",
        "",
        "| Id | Tipo | Pergunta | Primeiro acerto |",
        "|---|---|---|---|",
    ]
    for item in referencia:
        primeiro = medicao.primeiros_acertos[item["id"]]
        posicao = "nenhum" if primeiro is None else str(primeiro)
        linhas.append(f"| {item['id']} | {item['tipo']} | {item['pergunta']} | {posicao} |")
    return "\n".join(linhas) + "\n"


def main(saida: Path = RELATORIO, hoje: date | None = None) -> None:
    referencia = carregar_referencia()
    provedor = Gemini()
    # Uso normal da aplicação: conexão pooled.
    with banco.conectar() as conexao:
        medicao = medir(
            referencia, lambda pergunta, k: buscar(conexao, provedor, pergunta, k)
        )
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(gerar_relatorio(referencia, medicao, hoje or date.today()), encoding="utf-8")
    geral = medicao.medias["Geral"]
    numeros = ", ".join(f"{metrica} {geral[metrica]:.3f}" for metrica in METRICAS)
    print(f"Geral ({geral['perguntas']} perguntas): {numeros}")
    print(f"Relatório gravado em {saida}")


if __name__ == "__main__":
    main()
