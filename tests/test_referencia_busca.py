import json
from collections import Counter

import pytest

from encomendas_os import indexacao

ARQUIVO = indexacao.PASTA_DADOS / "referencia_busca.jsonl"
TIPOS = {"direta", "sinonimo", "valor_exato", "erro_digitacao"}
REFERENCIA = [json.loads(linha) for linha in ARQUIVO.read_text(encoding="utf-8").splitlines()]
TRECHOS = {
    nome: indexacao.ler_documento(indexacao.PASTA_DADOS / nome).trechos
    for nome in indexacao.ARQUIVOS
}


@pytest.mark.parametrize("item", REFERENCIA, ids=lambda item: item["id"])
def test_cada_pergunta_tem_os_campos_aprovados(item):
    assert set(item) == {"id", "pergunta", "tipo", "relevantes"}
    assert item["pergunta"].strip()
    assert item["tipo"] in TIPOS
    assert item["relevantes"]
    assert all(set(relevante) == {"origem", "contem"} for relevante in item["relevantes"])


@pytest.mark.parametrize("campo", ["id", "pergunta"])
def test_ids_e_perguntas_sao_unicos(campo):
    valores = [item[campo] for item in REFERENCIA]
    assert len(valores) == len(set(valores))


def test_respostas_cobrem_os_quatro_arquivos_indexados():
    origens = {r["origem"] for item in REFERENCIA for r in item["relevantes"]}
    assert origens == set(indexacao.ARQUIVOS)


def test_cada_tipo_dificil_tem_pelo_menos_tres_perguntas():
    tipos = Counter(item["tipo"] for item in REFERENCIA)
    assert all(tipos[tipo] >= 3 for tipo in ("sinonimo", "valor_exato", "erro_digitacao"))


@pytest.mark.parametrize(
    "relevante",
    [r for item in REFERENCIA for r in item["relevantes"]],
    ids=lambda r: f"{r['origem']}:{r['contem']}",
)
def test_cada_resposta_aponta_para_exatamente_um_trecho(relevante):
    trechos = TRECHOS[relevante["origem"]]
    assert sum(relevante["contem"] in trecho for trecho in trechos) == 1
