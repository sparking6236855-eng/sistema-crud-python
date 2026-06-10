from produtos import encontrar_produto



def test_encontrar_produto_existente():
    produtos = [
        {"nome": "Mouse", "preco": 50.00, "estoque": 1200},
        {"nome": "Teclado", "preco": 78.00, "estoque": 500}
    ]


    produto = encontrar_produto("Mouse", produtos)


    assert produto is not None
    assert produto['nome'] == "Mouse"
    assert produto['preco'] == 50.00






def test_encontrar_produto_inexistente():
    produtos = [
        {"nome": "Mouse", "preco": 50.00, "estoque": 1000}
    ]


    produto = encontrar_produto("Teclado Pro", produtos)


    assert produto is None