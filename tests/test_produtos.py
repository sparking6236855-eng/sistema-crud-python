from produtos import (
    adicionar_estoque,
    atualizar_produto,
    buscar_produto_por_id,
    buscar_produtos_por_nome,
    cadastrar_produto,
    listar_produtos,
    remover_produto,
    subtrair_estoque,
)


def test_cadastrar_e_buscar_produto():
    assert cadastrar_produto("mouse gamer", 150.90, 10) is True

    produto = listar_produtos()[0]

    assert produto["nome"] == "Mouse Gamer"
    assert produto["preco"] == 150.90
    assert buscar_produto_por_id(produto["id"])["estoque"] == 10


def test_bloquear_produto_duplicado():
    assert cadastrar_produto("Mouse", 50, 10) is True
    assert cadastrar_produto("mouse", 60, 20) is False
    assert len(listar_produtos()) == 1


def test_buscar_produto_por_nome_parcial():
    cadastrar_produto("Teclado Mecânico", 250, 5)
    cadastrar_produto("Mouse", 100, 10)

    encontrados = buscar_produtos_por_nome("teclado")

    assert len(encontrados) == 1
    assert encontrados[0]["nome"] == "Teclado Mecânico"


def test_atualizar_produto():
    cadastrar_produto("Mouse", 100, 10)
    produto_id = listar_produtos()[0]["id"]

    assert atualizar_produto(produto_id, "Mouse Pro", 180, 20) is True

    produto = buscar_produto_por_id(produto_id)
    assert produto["nome"] == "Mouse Pro"
    assert produto["preco"] == 180
    assert produto["estoque"] == 20


def test_movimentar_estoque():
    cadastrar_produto("Mouse", 100, 10)
    produto_id = listar_produtos()[0]["id"]

    assert adicionar_estoque(produto_id, 5) is True
    assert subtrair_estoque(produto_id, 8) is True
    assert buscar_produto_por_id(produto_id)["estoque"] == 7


def test_impedir_estoque_negativo():
    cadastrar_produto("Mouse", 100, 3)
    produto_id = listar_produtos()[0]["id"]

    assert subtrair_estoque(produto_id, 4) is False
    assert buscar_produto_por_id(produto_id)["estoque"] == 3


def test_remover_produto():
    cadastrar_produto("Mouse", 100, 3)
    produto_id = listar_produtos()[0]["id"]

    assert remover_produto(produto_id) is True
    assert buscar_produto_por_id(produto_id) is None
