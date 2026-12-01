from uuid import uuid4

import pytest

from encomendas_os import banco, migracoes


def conferir_isolamento(conexao, esquema):
    """Interrompe o teste antes de qualquer consulta se ele puder alcançar as tabelas reais."""
    assert "-pooler" not in conexao.info.host
    assert conexao.execute("SHOW search_path").fetchone()[0] == esquema


@pytest.fixture
def conexao_isolada():
    """Conexão em um esquema temporário, para os testes não tocarem nas tabelas reais."""
    esquema = f"teste_{uuid4().hex}"
    with banco.conectar(direta=True) as conexao:
        conexao.autocommit = True
        conexao.execute(f"CREATE SCHEMA {esquema}")
        try:
            # Sem public no caminho: nenhuma consulta do teste alcança as tabelas reais.
            conexao.execute(f"SET search_path TO {esquema}")
            conferir_isolamento(conexao, esquema)
            yield conexao
        finally:
            conexao.execute(f"DROP SCHEMA {esquema} CASCADE")


@pytest.fixture
def esquema(conexao_isolada):
    migracoes.aplicar_migracoes(conexao_isolada)
    return conexao_isolada
