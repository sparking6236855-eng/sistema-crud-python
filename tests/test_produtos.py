import sqlite3
import psycopg
from unittest.mock import MagicMock
import sistema_crud.produtos as produtos

def test_criar_produto_postgres_erro_conexao(monkeypatch):

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        MagicMock(side_effect=psycopg.Error("Falha na conexão"))
    )

    resultado = produtos.criar_produto_postgres("Notebook", 1500.0, 10)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "Erro ao cadastrar produto no banco de dados."

    produtos.conectar_postgres.assert_called_once()

def test_criar_produto_postgres_erro_banco(monkeypatch):

    conexao_falsa = MagicMock()

    conexao_falsa.cursor().execute.side_effect = psycopg.Error("Erro simulado")

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda: conexao_falsa
    )

    resultado = produtos.criar_produto_postgres("Notebook", 1500.0, 10)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "Erro ao cadastrar produto no banco de dados."

    conexao_falsa.commit.assert_not_called()

    conexao_falsa.rollback.assert_called_once()

    conexao_falsa.close.assert_called_once()

def test_criar_produto_postgres_estoque_zero(monkeypatch):

    conexao_falsa = MagicMock()

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda: conexao_falsa
    )

    resultado = produtos.criar_produto_postgres("Notebook", 1500.0, 0)

    assert resultado["sucesso"] is True

    conexao_falsa.cursor().execute.assert_called_once()

    conexao_falsa.commit.assert_called_once()

    conexao_falsa.close.assert_called_once()

    argumentos = conexao_falsa.cursor().execute.call_args

    assert argumentos.args[1] == ("Notebook", 1500.0, 0)

def test_criar_produto_postgres_estoque_negativo():

    resultado = produtos.criar_produto_postgres("Notebook", 1500.0, -5)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O estoque do produto não pode ser negativo."

def test_criar_produto_postgres_estoque_booleano():

    resultado = produtos.criar_produto_postgres("Notebook", 1500.0, True)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O estoque do produto não pode ser um valor booleano."

def test_criar_produto_postgres_estoque_invalido():

    resultado = produtos.criar_produto_postgres("Notebook", 1500.0, 5.5)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O estoque do produto deve ser um número inteiro."

def test_criar_produto_postgres_preco_negativo():

    resultado = produtos.criar_produto_postgres("Notebook", -50.0, 10)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O preço do produto deve ser maior que zero."

def test_criar_produto_postgres_preco_zero():

    resultado = produtos.criar_produto_postgres("Notebook", 0, 10)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O preço do produto deve ser maior que zero."

def test_criar_produto_postgres_preco_booleano():

    resultado = produtos.criar_produto_postgres("Notebook", True, 10)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O preço do produto não pode ser um valor booleano."

def test_criar_produto_postgres_preco_invalido():

    resultado = produtos.criar_produto_postgres("Notebook", "Cinquenta", 10)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O preço do produto deve ser um número."

def test_criar_produto_postgres_nome_vazio():

    resultado = produtos.criar_produto_postgres("   ", 50.0, 10)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O nome do produto não pode estar vazio."

def test_criar_produto_postgres_nome_invalido():

    resultado = produtos.criar_produto_postgres(123, 50.0, 10)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O nome do produto deve ser uma string."

def test_remover_produto_postgres_concorrencia_inexistente(monkeypatch):

    cursor_falso = MagicMock()

    cursor_falso.fetchone.side_effect = [("Notebook", True), None]

    cursor_falso.rowcount = 0

    conexao_falsa = MagicMock()

    conexao_falsa.cursor.return_value = cursor_falso

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda: conexao_falsa
    )

    resultado = produtos.remover_produto_ativo_postgres(3)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O produto não foi encontrado."

    conexao_falsa.commit.assert_not_called()

    conexao_falsa.rollback.assert_called_once()

    conexao_falsa.close.assert_called_once()

def test_remover_produto_postgres_concorrencia_inativo(monkeypatch):

    cursor_falso = MagicMock()

    cursor_falso.fetchone.side_effect = [("Notebook", True), (False,)]

    cursor_falso.rowcount = 0

    conexao_falsa = MagicMock()

    conexao_falsa.cursor.return_value = cursor_falso

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda: conexao_falsa
    )

    resultado = produtos.remover_produto_ativo_postgres(3)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O produto já está inativo."

    conexao_falsa.rollback.assert_called_once()

    conexao_falsa.commit.assert_not_called()

    conexao_falsa.close.assert_called_once()

def test_remover_produto_ativo_postgres_rowcount_zero(monkeypatch):

    cursor_falso = MagicMock()

    cursor_falso.fetchone.return_value = ["Notebook", True]

    cursor_falso.rowcount = 0

    conexao_falsa = MagicMock()

    conexao_falsa.cursor.return_value = cursor_falso

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda: conexao_falsa
    )

    resultado = produtos.remover_produto_ativo_postgres(3)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O produto não pôde ser desativado por erro no banco."

    conexao_falsa.rollback.assert_called_once()

    conexao_falsa.commit.assert_not_called()

    conexao_falsa.close.assert_called_once()

def test_remover_produto_ativo_postgres_erro_update(monkeypatch):

    cursor_falso = MagicMock()

    cursor_falso.fetchone.return_value = ("Notebook", True)

    cursor_falso.execute.side_effect = [None, psycopg.OperationalError("Falha no UPDATE")]

    conexao_falsa = MagicMock()

    conexao_falsa.cursor.return_value = cursor_falso

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda: conexao_falsa
    )

    resultado = produtos.remover_produto_ativo_postgres(3)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "Erro no banco."

    conexao_falsa.rollback.assert_called_once()

    conexao_falsa.close.assert_called_once()


def test_remover_produto_ativo_postgres_erro_banco(monkeypatch):

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda: (_ for _ in ()).throw(psycopg.OperationalError("Falha na conexão"))
    )

    resultado = produtos.remover_produto_ativo_postgres(3)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "Erro no banco."

def test_remover_produto_ativo_postgres_sucesso(monkeypatch):

    cursor_falso = MagicMock()

    cursor_falso.fetchone.return_value = ("Notebook", True)

    cursor_falso.rowcount = 1

    conexao_falsa = MagicMock()

    conexao_falsa.cursor.return_value = cursor_falso

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda : conexao_falsa
    )

    resultado = produtos.remover_produto_ativo_postgres(3)

    assert resultado["sucesso"] is True

    assert resultado["produto_id"] == 3

    assert resultado["nome"] == "Notebook"

    conexao_falsa.commit.assert_called_once()

    assert cursor_falso.execute.call_count == 2

    chamada_update = cursor_falso.execute.call_args_list[1]

    sql_update = chamada_update.args[0]

    assert "UPDATE produtos" in sql_update

    assert "SET ativo = FALSE" in sql_update

    assert chamada_update.args[1] == (3,)

def test_remover_produto_ativo_postgres_ja_inativo(monkeypatch):

    cursor_falso = MagicMock()

    cursor_falso.fetchone.return_value = ("Notebook", False)

    conexao_falsa = MagicMock()

    conexao_falsa.cursor.return_value = cursor_falso

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda: conexao_falsa
    )

    resultado = produtos.remover_produto_ativo_postgres(3)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O produto já está inativo."

def test_remover_produto_ativo_postgres_inexistente(monkeypatch):

    cursor_falso = MagicMock()

    cursor_falso.fetchone.return_value = None

    conexao_falsa = MagicMock()

    conexao_falsa.cursor.return_value = cursor_falso

    monkeypatch.setattr(
        produtos,
        "conectar_postgres",
        lambda : conexao_falsa
    )

    resultado = produtos.remover_produto_ativo_postgres(999)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O produto não foi encontrado."



def test_remover_produto_ativo_postgres_id_invalido():

    resultado = produtos.remover_produto_ativo_postgres(-1)

    resultado_zero = produtos.remover_produto_ativo_postgres(0)

    resultado_string = produtos.remover_produto_ativo_postgres("5")

    resultado_booleano = produtos.remover_produto_ativo_postgres(True)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O identificador do produto deve ser um número inteiro e positivo."

    assert resultado_zero["sucesso"] is False

    assert resultado_zero["erro"] == "O identificador do produto deve ser um número inteiro e positivo."

    assert resultado_string["sucesso"] is False

    assert resultado_string["erro"] == "O identificador do produto deve ser um número inteiro."

    assert resultado_booleano["sucesso"] is False

    assert resultado_booleano["erro"] == "O identificador do produto deve ser um número inteiro."



def test_cadastrar_e_buscar_produto(tmp_path, monkeypatch):

    caminho_banco_teste = tmp_path / "teste_cadastrar_e_buscar_produto.db"

    def conectar_fake():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    conexao = conectar_fake()

    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL
    )
    """)

    conexao.commit()

    conexao.close()

    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_fake
    )

    resultado =  produtos.cadastrar_produto("mouse gamer", 150.90, 10)

    assert resultado["sucesso"] is True

    assert isinstance(resultado["produto_id"], int)

    assert resultado["produto_id"] > 0

    assert isinstance(resultado["nome"], str)

    assert resultado["nome"] == "Mouse Gamer"

    assert resultado["preco"] == 150.90

    assert resultado["estoque"] == 10

    encontrado = produtos.buscar_produto_por_id(resultado["produto_id"])

    assert encontrado is not None

    assert encontrado['id'] == resultado["produto_id"]

    assert encontrado['nome'] == resultado["nome"]

    assert encontrado['preco'] == resultado["preco"]

    assert encontrado['estoque'] == resultado["estoque"]


def test_bloquear_produto_duplicado(tmp_path, monkeypatch):

    caminho_banco_teste = tmp_path / "teste_bloquear_produto_duplicado.db"

    def conexao_fake():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    conexao = conexao_fake()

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
        """, ("Mouse", 50.00, 10)
    )

    conexao.commit()

    conexao.close()

    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conexao_fake
    )


    cadastrar_duplicado = produtos.cadastrar_produto("mouse", 90.00, 100)

    assert cadastrar_duplicado["sucesso"] is False

    assert cadastrar_duplicado["erro"] == "Já existe um produto com esse nome."


    conexao_verificacao = conexao_fake()

    cursor_verificacao = conexao_verificacao.cursor()

    select_nome = cursor_verificacao.execute("""
    SELECT COUNT(*) AS total
    FROM produtos
    WHERE nome = ?
    """, ("Mouse",)).fetchone()


    assert select_nome['total'] == 1

    conexao_verificacao.close()


def test_buscar_produto_por_nome_parcial(tmp_path, monkeypatch):

    caminho_banco_teste = tmp_path / "teste_buscar_produto_por_nome_parcial.db"

    def conectar_banco_teste():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    conexao = conectar_banco_teste()

    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE COLLATE NOCASE,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL DEFAULT 1
    )
    """)

    cursor.execute("""INSERT INTO produtos (nome, preco, estoque) VALUES (?, ?, ?)
    """, ("Teclado Mecânico", 250.00, 5))

    cursor.execute("""INSERT INTO produtos (nome, preco, estoque) VALUES (?, ?, ?)
    """, ("Mouse", 100.00, 10))

    conexao.commit()

    conexao.close()

    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste

    )


    encontrados = produtos.buscar_produtos_por_nome("teclado")

    assert len(encontrados) == 1
    assert encontrados[0]["nome"] == "Teclado Mecânico"


def test_atualizar_produto(tmp_path, monkeypatch):

    caminho_banco_teste = tmp_path / "teste_atualizar_produto.db"

    def conectar_banco_teste():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    conexao = conectar_banco_teste()

    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE COLLATE NOCASE,
    preco REAL NOT NULL CHECK (preco > 0),
    estoque INTEGER NOT NULL CHECK (estoque >= 0),
    ativo INTEGER NOT NULL CHECK (ativo IN (0, 1)) DEFAULT 1
    )
    """)


    cursor.execute("""CREATE TABLE historico_precos (
    produto_id INTEGER,
    preco_antigo REAL,
    novo_preco REAL,
    data_hora TEXT
    )
    """)

    cursor_insert = cursor.execute("""INSERT INTO produtos (nome, preco, estoque, ativo) VALUES (?, ?, ?, ?)
    """, ("Mouse", 100.00, 10, 1))

    produto_id = cursor_insert.lastrowid


    conexao.commit()

    conexao.close()


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )

    def registrar_log_teste(mensagem):
        pass


    monkeypatch.setattr(
        produtos,
        "registrar_log",
        registrar_log_teste
    )

    resultado = produtos.atualizar_produto(produto_id, "Mouse Pro", 180.00, 20)


    assert resultado["sucesso"] is True

    assert resultado["produto_id"] == produto_id

    assert resultado["novo_nome"] == "Mouse Pro"

    assert resultado["novo_preco"] == 180.00

    assert resultado["novo_estoque"] == 20


    conexao_verificacao = conectar_banco_teste()

    cursor_verificacao = conexao_verificacao.cursor()


    produto_verificado = cursor_verificacao.execute("""SELECT nome, preco, estoque
                                  FROM produtos
                                  WHERE id = ?
                                  """, (produto_id,)).fetchone()

    assert produto_verificado is not None

    assert produto_verificado['nome'] == resultado["novo_nome"]

    assert produto_verificado['preco'] == resultado["novo_preco"]

    assert produto_verificado['estoque'] == resultado["novo_estoque"]


    historico_encontrado = cursor_verificacao.execute("""SELECT preco_antigo, novo_preco, data_hora
                                                         FROM historico_precos
                                                         WHERE produto_id = ?
                                                         """, (resultado["produto_id"],)).fetchone()


    assert historico_encontrado is not None


    assert historico_encontrado['preco_antigo'] == 100.00

    assert historico_encontrado['novo_preco'] == resultado["novo_preco"]

    assert historico_encontrado['data_hora'] != ""


    conexao_verificacao.close()

def test_movimentar_estoque(tmp_path, monkeypatch):

    caminho_banco_teste = tmp_path / "teste_movimentar_estoque.db"

    def conexao_fake():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    conexao = conexao_fake()

    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL
    )
    """)

    conexao.commit()

    conexao.close()

    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conexao_fake
    )

    resultado_cadastro = produtos.cadastrar_produto("Mouse", 100.00, 10)

    assert resultado_cadastro["sucesso"] is True

    produto_id = resultado_cadastro["produto_id"]

    resultado_adicao = produtos.adicionar_estoque(produto_id, 5)

    resultado_subtracao = produtos.subtrair_estoque(produto_id, 8)


    assert resultado_adicao is True

    assert resultado_subtracao is True

    produto_encontrado = produtos.buscar_produto_por_id(produto_id)["estoque"]

    assert produto_encontrado == 7


def test_impedir_estoque_negativo(tmp_path, monkeypatch):

    caminho_banco_teste = tmp_path / "teste_impedir_estoque_negativo.db"

    def conectar_fake():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    conexao = conectar_fake()

    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL
    )
    """)


    conexao.commit()

    conexao.close()

    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_fake
    )

    cadastro = produtos.cadastrar_produto("Cigarro", 200.00, 3)

    assert cadastro["sucesso"] is True

    produto_id = cadastro["produto_id"]

    subtraindo = produtos.subtrair_estoque(produto_id, 4)

    assert subtraindo is False

    conexao_verificacao = conectar_fake()

    cursor_verificacao = conexao_verificacao.cursor()

    estoque_encontrado = cursor_verificacao.execute("""SELECT estoque
                               FROM produtos
                               WHERE id = ?
                               """, (produto_id,)).fetchone()

    assert estoque_encontrado is not None

    assert estoque_encontrado['estoque'] == 3

    conexao_verificacao.close()





def test_remover_produto(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "teste_remover_produto.db"

    conexao = sqlite3.connect(caminho_banco_teste)

    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    ativo INTEGER NOT NULL CHECK (ativo IN (0, 1)))
    """)

    cursor_insert = cursor.execute(
        """INSERT INTO produtos (nome, ativo)
        VALUES (?, ?)""", ("Bola", 1)
    )

    produto_id = cursor_insert.lastrowid

    conexao.commit()

    conexao.close()

    def conectar_banco_teste():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )

    def registrar_log_teste(mensagem):
        pass

    monkeypatch.setattr(
        produtos,
        "registrar_log",
        registrar_log_teste
    )

    resultado = produtos.remover_produto_ativo(produto_id)

    assert resultado["sucesso"] is True

    assert resultado["produto_id"] == produto_id

    assert resultado["nome"] == "Bola"

    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    conexao_verificacao.row_factory = sqlite3.Row

    cursor_verificacao = conexao_verificacao.cursor()

    encontrado = cursor_verificacao.execute("""
    SELECT id, nome, ativo
    FROM produtos
    WHERE id = ?
    """, (produto_id,)).fetchone()

    assert encontrado is not None

    assert encontrado['id'] == resultado["produto_id"]

    assert encontrado['nome'] == resultado["nome"]

    assert encontrado['ativo'] == 0

    conexao_verificacao.close()



def test_remover_produto_rejeita_redundancia_desativando_produto_com_status_ja_inativo(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "teste_desativar_produto_ja_inativo_e_rejeitado.db"

    conexao = sqlite3.connect(caminho_banco_teste)

    conexao.row_factory = sqlite3.Row

    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    ativo INTEGER NOT NULL CHECK (ativo IN (0, 1)))
    """)

    cursor_insert = cursor.execute(
        """INSERT INTO produtos (nome, ativo)
        VALUES (?, ?)""", ("Carrinho", 0)
    )

    produto_id = cursor_insert.lastrowid

    conexao.commit()

    conexao.close()

    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )


    resultado = produtos.remover_produto_ativo(produto_id)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O produto já está inativo."

    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    conexao_verificacao.row_factory = sqlite3.Row

    cursor_verificacao = conexao_verificacao.cursor()

    ativo = cursor_verificacao.execute("""
    SELECT ativo
    FROM produtos
    WHERE id = ?
    """, (produto_id,)).fetchone()

    assert ativo is not None

    assert ativo['ativo'] == 0

    conexao_verificacao.close()




def test_atualizar_preco_produto_com_sucesso(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "teste_produtos.db"

    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    cursor_preparacao = conexao_preparacao.cursor()


    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    preco REAL NOT NULL
    )
    """)


    cursor_preparacao.execute("""
    CREATE TABLE historico_precos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produto_id INTEGER NOT NULL,
    preco_antigo REAL NOT NULL CHECK (preco_antigo > 0),
    novo_preco REAL NOT NULL CHECK (novo_preco > 0),
    data_hora TEXT NOT NULL,
    FOREIGN KEY (produto_id) REFERENCES produtos(id)
    )
    """)


    id_encontrado = cursor_preparacao.execute(
        """INSERT INTO produtos (preco)
        VALUES (?)
        """, (40.99,))

    produto_id = id_encontrado.lastrowid


    conexao_preparacao.commit()

    conexao_preparacao.close()


    def conectar_banco_teste():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.execute("PRAGMA foreign_keys = ON")
        ligacao.row_factory = sqlite3.Row

        return ligacao


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )


    def registrar_log_teste(mensagem):
        return None


    monkeypatch.setattr(
        produtos,
        "registrar_log",
        registrar_log_teste
    )


    resultado = produtos.atualizar_preco_produto(produto_id, 81.00)



    assert resultado["sucesso"] is True

    assert resultado["produto_id"] == produto_id

    assert resultado["preco_antigo"] == 40.99

    assert resultado["novo_preco"] == 81.00


    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    conexao_verificacao.row_factory = sqlite3.Row

    cursor_verificacao = conexao_verificacao.cursor()


    preco_verificado = cursor_verificacao.execute("""
    SELECT preco
    FROM produtos
    WHERE id = ?
    """, (resultado["produto_id"],))


    produto_verificado = preco_verificado.fetchone()


    assert produto_verificado['preco'] == 81.00


    encontrado = cursor_verificacao.execute(
        """
        SELECT produto_id, preco_antigo, novo_preco, data_hora
        FROM historico_precos
        WHERE produto_id = ?
        """,
        (resultado["produto_id"],)
    ).fetchone()

    assert encontrado is not None

    assert encontrado['produto_id'] == resultado["produto_id"]

    assert encontrado['preco_antigo'] == 40.99

    assert encontrado['novo_preco'] == 81.00

    assert isinstance(encontrado['data_hora'], str)

    conexao_verificacao.close()








def test_produto_inexistente_e_rejeitado_corretamente_por_atualizar_preco_produto(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "teste_produto_inexistente.db"

    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    cursor_preparacao = conexao_preparacao.cursor()

    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    preco REAL NOT NULL
    )
    """)

    conexao_preparacao.commit()

    conexao_preparacao.close()


    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )


    def teste_registrar_log(mensagem):
        return None


    monkeypatch.setattr(
        produtos,
        "registrar_log",
        teste_registrar_log
    )



    resultado = produtos.atualizar_preco_produto(999, 50.00)


    assert resultado["sucesso"] is False

    assert resultado["erro"] == "Produto não encontrado."






def test_atualizar_preco_produto_rejeita_novo_preco_igual_ao_antigo_preco(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "teste_novo_preco_igual_antigo_preco.db"

    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    cursor_preparacao = conexao_preparacao.cursor()


    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    preco REAL NOT NULL
    )
    """)


    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco)
        VALUES (?, ?)
        """, (1, 40.99))


    conexao_preparacao.commit()

    conexao_preparacao.close()



    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )



    resultado = produtos.atualizar_preco_produto(1, 40.99)


    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O novo preço não deve ser igual ao preço antigo."





def test_atualizar_preco_produto_rejeita_valor_booleano_para_produto_id():


    resultado = produtos.atualizar_preco_produto(True, 50.00)


    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O identificador do produto deve ser inteiro e não booleano."




def test_atualizar_preco_produto_rejeita_valor_booleano_para_novo_preco():

    resultado = produtos.atualizar_preco_produto(1, True)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O novo preço deve ser inteiro ou decimal não booleano."



def test_atualizar_preco_produto_rejeita_valor_float_NaN_para_novo_preco():

    resultado = produtos.atualizar_preco_produto(1, float("nan"))

    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O novo preço deve ser um valor numérico finito."




def test_atualizar_preco_produto_rejeita_valor_de_novo_preco_maior_que_1_000_000_00():

    resultado = produtos.atualizar_preco_produto(1, 10**1000)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == ("O novo preço deve ser maior que zero "
                                 "e menor ou igual a 1_000_000,00.")





def test_atualizar_preco_produto_rejeita_novo_preco_com_o_valor_arredondado_para_zero():

    resultado = produtos.atualizar_preco_produto(1, 0.004)

    assert resultado["sucesso"] is False

    assert resultado["erro"] == ("O novo preço deve ser maior que zero "
                                 "e menor ou igual a 1_000_000,00.")




def test_atualizar_preco_produto_passa_com_sucesso_caso_limite_de_valor_arredondado_para_1_000_000_00(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "test_caso_limite_apos_arredondar.db"

    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    conexao_preparacao.row_factory = sqlite3.Row

    cursor_preparacao = conexao_preparacao.cursor()

    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    preco REAL NOT NULL
    )
    """)

    cursor_preparacao.execute("""
    CREATE TABLE historico_precos (
    produto_id INTEGER,
    preco_antigo REAL,
    novo_preco REAL,
    data_hora TEXT
    )
    """)


    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco)
        VALUES (?, ?)
        """, (1, 40.99))


    conexao_preparacao.commit()

    conexao_preparacao.close()


    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )


    def registrar_log_teste(mensagem):
        return None


    monkeypatch.setattr(
        produtos,
        "registrar_log",
        registrar_log_teste
    )


    resultado = produtos.atualizar_preco_produto(1, 999_999.999)


    assert resultado["sucesso"] is True

    assert resultado["produto_id"] == 1

    assert resultado["novo_preco"] == 1_000_000.00

    assert resultado["preco_antigo"] == 40.99

    data_hora = resultado["data_hora"]


    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    conexao_verificacao.row_factory = sqlite3.Row

    cursor_verificacao = conexao_verificacao.cursor()

    cursor_verificacao.execute("""
    SELECT preco
    FROM produtos
    WHERE id = ?
    """, (1,))


    preco_verificado = cursor_verificacao.fetchone()

    assert preco_verificado[0] == resultado["novo_preco"]

    produto_historico = cursor_verificacao.execute("""SELECT produto_id, preco_antigo, novo_preco, data_hora
                                  FROM historico_precos
                                  WHERE produto_id = ?
                                  """, (resultado["produto_id"],)).fetchone()


    assert produto_historico is not None


    assert produto_historico['preco_antigo'] == resultado["preco_antigo"]

    assert produto_historico['novo_preco'] == resultado["novo_preco"]

    assert produto_historico['data_hora'] == data_hora

    conexao_verificacao.close()





def test_atualizar_preco_produto_rejeita_novo_preco_com_valor_maior_que_1_000_000_00():

    resultado = produtos.atualizar_preco_produto(1, 1_000_000.01)


    assert resultado["sucesso"] is False

    assert resultado["erro"] == ("O novo preço deve ser maior que zero "
                                 "e menor ou igual a 1_000_000,00.")





def test_atualizar_preco_produto_retorna_erro_no_banco_de_dados_corretamente(monkeypatch):

    def conectar_banco_teste_erro():
        raise sqlite3.Error("Erro simulado")


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste_erro
    )


    resultado = produtos.atualizar_preco_produto(1, 50.00)


    assert resultado["sucesso"] is False

    assert resultado["erro"] == "Não foi possível atualizar o preço por erro no banco."





def test_atualizar_preco_produto_mantem_sucesso_quando_registrar_log_falha(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "teste_venda_mantida_com_sucesso_apesar_de_erro_no_log.db"

    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    conexao_preparacao.row_factory = sqlite3.Row

    cursor_preparacao = conexao_preparacao.cursor()


    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    preco REAL NOT NULL
    )
    """)


    cursor_preparacao.execute("""CREATE TABLE historico_precos (
    produto_id INTEGER,
    preco_antigo REAL,
    novo_preco REAL,
    data_hora TEXT
    )
    """)


    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco)
        VALUES (?, ?)
        """, (1, 40.99)
    )

    conexao_preparacao.commit()

    conexao_preparacao.close()


    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )


    def registrar_log_com_falha_teste(mensagem):
        raise OSError("Teste log com falha simulada")


    monkeypatch.setattr(
        produtos,
        "registrar_log",
        registrar_log_com_falha_teste
    )


    resultado = produtos.atualizar_preco_produto(1, 81.00)


    assert resultado["sucesso"] is True

    assert resultado["produto_id"] == 1

    assert resultado["novo_preco"] == 81.00

    assert resultado["preco_antigo"] == 40.99

    assert resultado["data_hora"] != ""

    data_hora = resultado["data_hora"]


    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    conexao_verificacao.row_factory = sqlite3.Row

    cursor_verificacao = conexao_verificacao.cursor()


    cursor_verificacao.execute("""
    SELECT preco
    FROM produtos
    WHERE id = ?
    """, (1,))


    preco_verificado = cursor_verificacao.fetchone()

    assert preco_verificado is not None

    assert preco_verificado[0] == resultado["novo_preco"]

    historico_produto = cursor_verificacao.execute("""SELECT produto_id, preco_antigo, novo_preco, data_hora
                                  FROM historico_precos
                                  WHERE produto_id = ?
                                  """, (resultado["produto_id"],)).fetchone()

    assert historico_produto is not None

    assert historico_produto['preco_antigo'] == resultado["preco_antigo"]

    assert historico_produto['novo_preco'] == resultado["novo_preco"]

    assert historico_produto['data_hora'] == data_hora

    conexao_verificacao.close()




def test_atualizar_preco_produto_faz_rollback_se_historico_falhar(monkeypatch, tmp_path):


    caminho_banco_teste = tmp_path / "teste_atualizar_preco_produto_faz_rollback_se_houver_falha_no_historico_preco.db"

    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    conexao_preparacao.row_factory = sqlite3.Row

    cursor_preparacao = conexao_preparacao.cursor()

    cursor_preparacao.execute("""
        CREATE TABLE produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        preco REAL NOT NULL
        )
        """)

    id_encontrado = cursor_preparacao.execute(
        """INSERT INTO produtos (preco)
        VALUES (?)""", (40.99,)
    )

    produto_id = id_encontrado.lastrowid

    def conectar_banco_teste():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste

    )

    conexao_preparacao.commit()

    conexao_preparacao.close()


    resultado = produtos.atualizar_preco_produto(produto_id, 81.00)


    assert resultado["sucesso"] is False

    assert resultado["erro"] == "Não foi possível atualizar o preço por erro no banco."

    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    conexao_verificacao.row_factory = sqlite3.Row

    cursor_verificacao = conexao_verificacao.cursor()


    preco_encontrado = cursor_verificacao.execute(
        """SELECT preco
        FROM produtos
        WHERE id = ?
        """, (produto_id,)
    ).fetchone()


    assert preco_encontrado is not None


    assert preco_encontrado['preco']  == 40.99


    conexao_verificacao.close()





def test_consultar_historico_precos_rejeita_booleanos():

    valores = True, False

    for valor in valores:

        response = produtos.consultar_historico_de_precos_dos_produtos(valor)

        assert response['sucesso'] is False

        assert response['erro'] == "O identificador do produto deve ser um número inteiro."






def test_cadastrar_produto_erro_conexao(monkeypatch):

    def conectar_banco_com_erro():
        raise sqlite3.OperationalError("Falha simulada no banco.")


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_com_erro
    )

    resultado = produtos.cadastrar_produto("Mouse", 100.00, 10)


    assert resultado["sucesso"] is False and resultado["erro"] == "Não foi possível cadastrar o produto por erro no banco."