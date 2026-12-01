import hashlib

from encomendas_os import indexacao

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
