from sistema_crud.banco import conectar_postgres, criar_tabela_produtos_postgres
import pytest
from sistema_crud.produtos import criar_produto_postgres
from decimal import Decimal
import psycopg

def test_substituir_banco_postgres_oficial_temporariamente_pelo_banco_de_teste(monkeypatch):

    monkeypatch.setenv(
        "PGDATABASE",
        "sistema_crud_test"
    )

    conexao = conectar_postgres()

    try:
        cursor = conexao.cursor()

        cursor.execute("SELECT current_database()")

        nome_banco = cursor.fetchone()

        assert nome_banco[0] == "sistema_crud_test"

    finally:
        conexao.close()


@pytest.fixture
def banco_postgres_teste(monkeypatch):

    monkeypatch.setenv(
        "PGDATABASE",
        "sistema_crud_test"
    )

    banco_confirmado = False

    conexao = conectar_postgres()

    try:
        cursor = conexao.cursor()

        cursor.execute("SELECT current_database()")

        nome_banco = cursor.fetchone()

        if nome_banco[0] != "sistema_crud_test":
            raise RuntimeError("Conexão com o banco incorreto.")

        banco_confirmado = True

        criar_tabela_produtos_postgres()

        yield conexao

    finally:
        try:
            if banco_confirmado:
                conexao.rollback()
                cursor.execute("DELETE FROM produtos")
                conexao.commit()
        finally:
            conexao.close()



def test_tabela_produtos_foi_criada(banco_postgres_teste):

    cursor = banco_postgres_teste.cursor()

    cursor.execute("SELECT to_regclass('public.produtos')")

    encontrada = cursor.fetchone()

    assert encontrada[0] is not None

def test_criar_produto_postgres_com_sucesso(banco_postgres_teste):

    resultado = criar_produto_postgres("Notebook", Decimal("1500.00"), 10)

    assert resultado["sucesso"] is True

    assert resultado["mensagem"] == "Produto cadastrado com sucesso."

    cursor = banco_postgres_teste.cursor()

    cursor.execute("""SELECT nome, preco, estoque
                      FROM produtos
                      WHERE nome = %s
                      """, ("Notebook",))

    produto = cursor.fetchone()

    assert produto is not None

    assert produto[0] == "Notebook"

    assert produto[1] == Decimal("1500.00")

    assert produto[2] == 10


def test_postgres_rejeita_nome_invalido(banco_postgres_teste):

    cursor = banco_postgres_teste.cursor()

    with pytest.raises(psycopg.errors.CheckViolation):
        cursor.execute("""INSERT INTO produtos (nome, preco, estoque) VALUES (%s, %s, %s)
        """, ('   ', 1500.00, 10))