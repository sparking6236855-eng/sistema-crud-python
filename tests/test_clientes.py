from clientes import encontrar_cliente


def test_encontrar_cliente_existente():
    clientes = [
        {"nome": "Ana", "idade": 30, "email": "ana@gmail.com"},
        {"nome": "Marcos", "idade": 28, "email": "marcos@gmail.com"}
    ]


    cliente = encontrar_cliente("Ana", clientes)


    assert cliente is not None
    assert cliente['nome'] == "Ana"
    assert cliente['email'] == "ana@gmail.com"





def test_encontrar_cliente_inexistente():
    clientes = [
        {"nome": "Ana", "idade": 30, "email": "ana@gmail.com"}
    ]


    cliente = encontrar_cliente("Marcos", clientes)


    assert cliente is None

