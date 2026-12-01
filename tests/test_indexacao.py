import hashlib
import os
from contextlib import contextmanager
from types import SimpleNamespace

import pytest
from dotenv import load_dotenv

from encomendas_os import indexacao
from encomendas_os.provedores import ErroDoProvedor

load_dotenv()
sem_banco = pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"),
    reason="Requer as URLs do banco no .env.",
)

MARKDOWN = """# Cardápio

Confeitaria fictícia.

## Bolos

- Bolo de chocolate

### Tamanhos

Por quilo.

## Sem corpo

## Doces

Brigadeiro.
"""


def test_markdown_vira_um_trecho_por_secao_com_a_introducao_e_sem_secoes_vazias():
    assert indexacao.dividir_markdown(MARKDOWN) == [
        "Confeitaria fictícia.",
        "## Bolos\n\n- Bolo de chocolate\n\n### Tamanhos\n\nPor quilo.",
        "## Doces\n\nBrigadeiro.",
    ]


def test_markdown_tira_so_a_primeira_linha_de_titulo():
    texto = "Antes do título.\n# Cardápio\n\n## Bolos\n\n# Outro título\nChocolate.\n"
    assert indexacao.dividir_markdown(texto) == [
        "Antes do título.",
        "## Bolos\n\n# Outro título\nChocolate.",
    ]


def test_markdown_sem_introducao_comeca_na_primeira_secao():
    assert indexacao.dividir_markdown("# Políticas\n\n## Prazos\n\n3 dias.\n") == [
        "## Prazos\n\n3 dias."
    ]


def test_jsonl_vira_um_trecho_por_linha_nao_vazia():
    texto = '{"id": "P001"}\n\n  {"id": "P002"}  \n'
    assert indexacao.dividir_jsonl(texto) == ['{"id": "P001"}', '{"id": "P002"}']


def test_titulo_vem_da_primeira_linha_de_nivel_um():
    assert indexacao.extrair_titulo("texto\n# Cardápio\n## Bolos", "cardapio.md") == "Cardápio"


def test_sem_titulo_usa_o_nome_do_arquivo():
    assert indexacao.extrair_titulo('{"id": "P001"}', "pedidos.jsonl") == "pedidos.jsonl"


def test_quebras_do_windows_nao_mudam_o_conteudo_nem_o_hash(tmp_path):
    (tmp_path / "unix.md").write_bytes("# Título\n\n## A\n\nTexto\n".encode())
    (tmp_path / "windows.md").write_bytes("# Título\r\n\r\n## A\r\n\r\nTexto\r\n".encode())

    unix = indexacao.ler_documento(tmp_path / "unix.md")
    windows = indexacao.ler_documento(tmp_path / "windows.md")

    esperado = hashlib.sha256("# Título\n\n## A\n\nTexto\n".encode()).hexdigest()
    assert unix.hash == windows.hash == esperado
    assert windows.conteudo == "# Título\n\n## A\n\nTexto\n"


def test_ler_documento_reune_origem_titulo_e_trechos(tmp_path):
    (tmp_path / "pedidos.jsonl").write_text('{"id": "P001"}\n{"id": "P002"}\n', encoding="utf-8")

    documento = indexacao.ler_documento(tmp_path / "pedidos.jsonl")

    assert documento.origem == "pedidos.jsonl"
    assert documento.titulo == "pedidos.jsonl"
    assert documento.trechos == ['{"id": "P001"}', '{"id": "P002"}']


def test_os_quatro_arquivos_da_confeitaria_sao_lidos_com_titulo_e_trechos():
    pasta = indexacao.PASTA_DADOS
    documentos = [indexacao.ler_documento(pasta / nome) for nome in indexacao.ARQUIVOS]

    assert [(d.origem, d.titulo, len(d.trechos)) for d in documentos] == [
        ("cardapio.md", "Cardápio da Confeitaria Doce Exemplo", 5),
        ("tabela_precos.md", "Tabela de preços da Confeitaria Doce Exemplo", 6),
        ("politicas.md", "Políticas da Confeitaria Doce Exemplo", 8),
        ("pedidos_anteriores.jsonl", "pedidos_anteriores.jsonl", 8),
    ]


class ProvedorFalso:
    """Devolve um vetor por texto, preenchido com a posição do texto, e guarda as chamadas."""

    def __init__(self, falhar_em=None, faltar_vetor=False):
        self.chamadas = []
        self._falhar_em = falhar_em
        self._faltar_vetor = faltar_vetor

    def gerar_embeddings(self, textos, uso, dimensao=3072, titulo=None):
        self.chamadas.append({"textos": textos, "uso": uso, "dimensao": dimensao, "titulo": titulo})
        if self._falhar_em is not None and titulo == self._falhar_em:
            raise ErroDoProvedor("Limite de cota do Gemini atingido. Aguarde e tente de novo.")
        vetores = [[float(posicao + 1)] * dimensao for posicao in range(len(textos))]
        return vetores[:-1] if self._faltar_vetor else vetores


def escrever(pasta, nome, texto):
    (pasta / nome).write_text(texto, encoding="utf-8")


def ler_vetor(texto):
    return [float(valor) for valor in texto.strip("[]").split(",")]


def documentos_da_origem(conexao, origem):
    return conexao.execute(
        "SELECT id, titulo, conteudo, hash FROM documentos WHERE origem = %s ORDER BY id",
        (origem,),
    ).fetchall()


def vigentes(conexao):
    return conexao.execute(
        "SELECT origem, ordem, conteudo FROM trechos_vigentes ORDER BY origem, ordem"
    ).fetchall()


@sem_banco
def test_primeira_indexacao_grava_documento_trechos_e_vetores(esquema, tmp_path):
    texto = "# Políticas\n\n## Prazos\n\n3 dias.\n\n## Sinal\n\n50%.\n"
    escrever(tmp_path, "politicas.md", texto)
    provedor = ProvedorFalso()

    resultado = indexacao.indexar(esquema, provedor, tmp_path, ["politicas.md"])

    assert resultado == [("politicas.md", 2)]
    [(documento_id, titulo, conteudo, hash_)] = documentos_da_origem(esquema, "politicas.md")
    assert (titulo, conteudo) == ("Políticas", texto)
    assert hash_ == hashlib.sha256(texto.encode()).hexdigest()
    trechos = esquema.execute(
        """
        SELECT ordem, conteudo, embedding::text FROM trechos
        WHERE documento_id = %s ORDER BY ordem
        """,
        (documento_id,),
    ).fetchall()
    assert [(ordem, conteudo) for ordem, conteudo, _ in trechos] == [
        (0, "## Prazos\n\n3 dias."),
        (1, "## Sinal\n\n50%."),
    ]
    assert [ler_vetor(vetor) for *_, vetor in trechos] == [[1.0] * 768, [2.0] * 768]
    assert provedor.chamadas == [
        {
            "textos": ["## Prazos\n\n3 dias.", "## Sinal\n\n50%."],
            "uso": "documento",
            "dimensao": 768,
            "titulo": "Políticas",
        }
    ]


@sem_banco
def test_indexar_de_novo_sem_mudancas_nao_grava_nem_chama_o_provedor(esquema, tmp_path):
    escrever(tmp_path, "politicas.md", "# Políticas\n\n## Prazos\n\n3 dias.\n")
    provedor = ProvedorFalso()
    indexacao.indexar(esquema, provedor, tmp_path, ["politicas.md"])

    resultado = indexacao.indexar(esquema, provedor, tmp_path, ["politicas.md"])

    assert resultado == [("politicas.md", None)]
    assert len(provedor.chamadas) == 1
    assert esquema.execute("SELECT count(*) FROM documentos").fetchone() == (1,)
    assert esquema.execute("SELECT count(*) FROM trechos").fetchone() == (1,)


@sem_banco
def test_arquivo_alterado_vira_nova_versao_e_so_ela_e_vigente(esquema, tmp_path):
    provedor = ProvedorFalso()
    escrever(tmp_path, "politicas.md", "# Políticas\n\n## Prazos\n\n3 dias.\n")
    indexacao.indexar(esquema, provedor, tmp_path, ["politicas.md"])
    escrever(tmp_path, "politicas.md", "# Políticas\n\n## Prazos\n\n5 dias.\n")

    resultado = indexacao.indexar(esquema, provedor, tmp_path, ["politicas.md"])

    assert resultado == [("politicas.md", 1)]
    assert len(documentos_da_origem(esquema, "politicas.md")) == 2
    # A versão anterior continua guardada com o seu trecho, só fora da busca.
    assert esquema.execute("SELECT count(*) FROM trechos").fetchone() == (2,)
    assert vigentes(esquema) == [("politicas.md", 0, "## Prazos\n\n5 dias.")]


@sem_banco
def test_voltar_a_um_conteudo_antigo_o_torna_vigente_de_novo(esquema, tmp_path):
    provedor = ProvedorFalso()
    antigo = "# Políticas\n\n## Prazos\n\n3 dias.\n"
    novo = "# Políticas\n\n## Prazos\n\n5 dias.\n"
    for texto in (antigo, novo, antigo):
        escrever(tmp_path, "politicas.md", texto)
        resultado = indexacao.indexar(esquema, provedor, tmp_path, ["politicas.md"])

    assert resultado == [("politicas.md", 1)]
    versoes = [conteudo for _, _, conteudo, _ in documentos_da_origem(esquema, "politicas.md")]
    assert versoes == [novo, antigo]
    assert vigentes(esquema) == [("politicas.md", 0, "## Prazos\n\n3 dias.")]
    assert len(provedor.chamadas) == 3


@sem_banco
def test_falha_do_provedor_nao_grava_o_arquivo_e_mantem_os_anteriores(esquema, tmp_path):
    escrever(tmp_path, "cardapio.md", "# Cardápio\n\n## Bolos\n\nChocolate.\n")
    escrever(tmp_path, "politicas.md", "# Políticas\n\n## Prazos\n\n3 dias.\n")

    with pytest.raises(RuntimeError, match="politicas.md"):
        indexacao.indexar(
            esquema, ProvedorFalso(falhar_em="Políticas"), tmp_path, ["cardapio.md", "politicas.md"]
        )

    assert vigentes(esquema) == [("cardapio.md", 0, "## Bolos\n\nChocolate.")]
    assert documentos_da_origem(esquema, "politicas.md") == []


@sem_banco
def test_vetor_faltando_nao_grava_nada_do_arquivo(esquema, tmp_path):
    escrever(tmp_path, "politicas.md", "# Políticas\n\n## Prazos\n\n3 dias.\n\n## Sinal\n\n50%.\n")

    with pytest.raises(RuntimeError, match="politicas.md"):
        indexacao.indexar(esquema, ProvedorFalso(faltar_vetor=True), tmp_path, ["politicas.md"])

    assert esquema.execute("SELECT count(*) FROM documentos").fetchone() == (0,)
    assert esquema.execute("SELECT count(*) FROM trechos").fetchone() == (0,)


def test_comando_usa_a_conexao_pooled_e_imprime_uma_linha_por_arquivo(monkeypatch, capsys):
    resultados = [("cardapio.md", 5), ("politicas.md", None)]
    pedidos = []
    autocommit_ao_indexar = []
    provedor = object()

    @contextmanager
    def conectar_falso(direta=False):
        pedidos.append(direta)
        yield SimpleNamespace(autocommit=False)

    def indexar_falso(conexao, provedor_recebido):
        autocommit_ao_indexar.append(conexao.autocommit)
        assert provedor_recebido is provedor
        return resultados

    monkeypatch.setattr(indexacao.banco, "conectar", conectar_falso)
    monkeypatch.setattr(indexacao, "Gemini", lambda: provedor)
    monkeypatch.setattr(indexacao, "indexar", indexar_falso)

    indexacao.main()

    assert pedidos == [False]
    assert autocommit_ao_indexar == [True]
    capturado = capsys.readouterr()
    assert capturado.out == "cardapio.md: 5 trechos indexados\npoliticas.md: sem mudanças\n"
    assert capturado.err == ""


def test_comando_com_falha_nao_imprime_url_nem_chave(monkeypatch, capsys):
    segredos = ["postgresql://usuario:senha-ficticia@banco.exemplo/db", "chave-ficticia-123"]
    monkeypatch.setenv("DATABASE_URL_POOLED", segredos[0])
    monkeypatch.setenv("GEMINI_API_KEY", segredos[1])

    @contextmanager
    def conectar_falso(direta=False):
        yield SimpleNamespace(autocommit=False)

    def indexar_falhando(conexao, provedor):
        raise RuntimeError("Falha ao indexar politicas.md.") from ErroDoProvedor(
            "Limite de cota do Gemini atingido. Aguarde e tente de novo."
        )

    monkeypatch.setattr(indexacao.banco, "conectar", conectar_falso)
    monkeypatch.setattr(indexacao, "Gemini", lambda: object())
    monkeypatch.setattr(indexacao, "indexar", indexar_falhando)

    with pytest.raises(RuntimeError, match="politicas.md") as erro:
        indexacao.main()

    capturado = capsys.readouterr()
    textos = [capturado.out, capturado.err, str(erro.value), str(erro.value.__cause__)]
    assert capturado.out == ""
    assert not any(segredo in texto for segredo in segredos for texto in textos)
