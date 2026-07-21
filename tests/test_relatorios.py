from clientes import alterar_status_cliente, cadastrar_cliente
from produtos import cadastrar_produto
from relatorios import obter_relatorio_clientes_status, obter_relatorio_produtos


def test_relatorio_clientes_status():
    cadastrar_cliente("Ana", 30, "ana@gmail.com")
    cadastrar_cliente("João", 20, "joao@gmail.com")
    alterar_status_cliente(
        "joao@gmail.com", 0, "Cadastro inativado para teste", simular=False
    )

    relatorio = obter_relatorio_clientes_status()

    assert relatorio == {
        "total_clientes": 2,
        "total_ativos": 1,
        "total_inativos": 1,
        "porcentagem_ativos": 50.0,
        "porcentagem_inativos": 50.0,
    }


def test_relatorio_produtos():
    cadastrar_produto("Mouse", 100, 2)
    cadastrar_produto("Teclado", 50, 4)

    relatorio = obter_relatorio_produtos()

    assert relatorio == {
        "total_produtos": 2,
        "total_unidades": 6,
        "valor_estoque": 400.0,
    }
