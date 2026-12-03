import sqlite3

from sistema_crud.clientes import alterar_status_cliente, cadastrar_cliente
import sistema_crud.produtos as produtos
import sistema_crud.relatorios as relatorios


def test_relatorio_clientes_status():
    cadastrar_cliente("Ana", 30, "ana@gmail.com")
    cadastrar_cliente("João", 20, "joao@gmail.com")
    alterar_status_cliente(
        "joao@gmail.com", 0, "Cadastro inativado para teste", simular=False
    )

    relatorio = relatorios.obter_relatorio_clientes_status()

    assert relatorio == {
        "total_clientes": 2,
        "total_ativos": 1,
        "total_inativos": 1,
        "porcentagem_ativos": 50.0,
        "porcentagem_inativos": 50.0,
    }


def test_relatorio_produtos(tmp_path, monkeypatch):

    caminho_banco_teste = tmp_path / "teste_relatorio_produtos.db"

    def conectar_fake():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    conexao = conectar_fake()

    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL
    )
    """)

    cursor.execute(
        """INSERT INTO produtos (nome, preco, estoque) VALUES (?, ?, ?)
        """, ("Mouse", 100.00, 2)
    )


    cursor.execute(
        """INSERT INTO produtos (nome, preco, estoque) VALUES (?, ?, ?)
        """, ("Teclado", 50.00, 4)
    )

    conexao.commit()

    conexao.close()



    monkeypatch.setattr(
        relatorios,
        "conectar_banco",
        conectar_fake
    )


    resultado = relatorios.obter_relatorio_produtos()


    assert resultado["total_produtos"] == 2

    assert resultado["total_unidades"] == 6

    assert resultado["valor_estoque"] == 400.0
