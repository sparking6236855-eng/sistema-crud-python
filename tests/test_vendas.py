import sqlite3

import vendas
from vendas import registrar_venda



def test_registrar_venda_com_sucesso(monkeypatch, tmp_path):
    caminho_banco_teste = tmp_path / "teste_vendas.db"
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)
    cursor_preparacao = conexao_preparacao.cursor()


    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """
    )


    cursor_preparacao.execute(
        """
        CREATE TABLE produtos (
        id INTEGER PRIMARY KEY,
        preco REAL NOT NULL,
        estoque INTEGER NOT NULL,
        ativo INTEGER NOT NULL
        )
        """)


    cursor_preparacao.execute(
        """
        CREATE TABLE vendas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        produto_id INTEGER NOT NULL,
        quantidade INTEGER NOT NULL,
        valor_unitario REAL NOT NULL,
        valor_total REAL NOT NULL,
        data_hora TEXT NOT NULL
        )
        """
    )


    cursor_preparacao.execute(
        "INSERT INTO clientes (id) VALUES (?)",
    (1,)
    )


    cursor_preparacao.execute(
        """
        INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)
        """,
        (3, 25.00, 10, 1)
    )

    conexao_preparacao.commit()
    conexao_preparacao.close()

    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)

    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )


    monkeypatch.setattr(
        vendas,
        "registrar_log",
        lambda mensagem: None
    )


    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )


    conexao = sqlite3.connect(caminho_banco_teste)

    venda_salva = conexao.execute(
        """
        SELECT cliente_id, produto_id, quantidade,
               valor_unitario, valor_total, data_hora
        FROM vendas
        WHERE id = ?
        """,
        (resultado["venda_id"],)
    ).fetchone()


    produto_salvo = conexao.execute(
        "SELECT estoque FROM produtos WHERE id = ?",
        (3,)
    ).fetchone()


    quantidade_vendas = conexao.execute(
        "SELECT COUNT(*) FROM vendas"
    ).fetchone()[0]


    conexao.close()


    assert quantidade_vendas == 1

    assert produto_salvo is not None
    assert produto_salvo[0] == 8


    assert venda_salva is not None
    assert venda_salva[0] == 1
    assert venda_salva[1] == 3
    assert venda_salva[2] == 2
    assert venda_salva[3] == 25.00
    assert venda_salva[4] == 50.00
    assert venda_salva[5] == resultado["data_hora"]

    assert resultado["sucesso"] is True
    assert resultado["cliente_id"] == 1
    assert resultado["produto_id"] == 3
    assert resultado["quantidade"] == 2
    assert resultado["valor_unitario"] == 25.00
    assert resultado["valor_total"] == 50.00
    assert isinstance(resultado["venda_id"], int)
    assert resultado["venda_id"] > 0
    assert isinstance(resultado["data_hora"], str)
    assert resultado["data_hora"] != ""
    assert len(resultado["data_hora"]) == 19
    assert resultado["data_hora"][4] == "-"
    assert resultado["data_hora"][7] == "-"
    assert resultado["data_hora"][10] == " "
    assert resultado["data_hora"][13] == ":"
    assert resultado["data_hora"][16] == ":"







def test_registrar_venda_rejeita_cliente_id_booleano(monkeypatch):
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        lambda: sqlite3.connect(":memory:")
    )

    resultado = registrar_venda(
        cliente_id=True,
        produto_id =3,
        quantidade=2

    )


    assert resultado["sucesso"] is False
    assert resultado["erro"] == (
        "Os identificadores e a quantidade devem ser números inteiros."
                                 )





def test_registrar_venda_rejeita_quantidade_zero(monkeypatch):
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        lambda: sqlite3.connect(":memory:")
    )

    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=0
    )


    assert resultado["sucesso"] is False
    assert resultado["erro"] == ("Os identificadores e a quantidade devem ser maiores que zero.")





def test_registrar_venda_rejeita_quantidade_negativa(monkeypatch):
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        lambda: sqlite3.connect(":memory:")
    )


    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=-2
    )


    assert resultado["sucesso"] is False
    assert resultado["erro"] == ("Os identificadores e a quantidade devem ser maiores que zero.")





def test_registrar_venda_rejeita_cliente_inexistente(monkeypatch, tmp_path):
    #Criar o caminho do banco temporario
    caminho_banco_teste = tmp_path / "teste_cliente_inexistente.db"

    #Criar a conexão de preparação
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    #Criar o cursor de preparação
    cursor_preparacao = conexao_preparacao.cursor()

    #Criar tabela clientes vazia
    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """
    )

    #Confirma a criação da tabela vazia
    conexao_preparacao.commit()

    #Encerra a conexão usada apenas na preparação
    conexao_preparacao.close()

    #Faz registrar_venda() usar o banco temporario
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )

    #Procura o cliente 1 em uma tabela clientes vazia
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )

    #Confirma que a venda foi recusada
    assert resultado["sucesso"] is False

    assert resultado["erro"] == "Cliente não encontrado."



def test_registrar_venda_rejeita_produto_inexistente(monkeypatch, tmp_path):
    #Cria o caminho de um banco exclusivo para este teste
    caminho_banco_teste = tmp_path / "teste_produto_inexistente.db"

    #Abre o banco temporário para criar suas tabelas
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    #Criar o cursor que executara os comandos SQL de preparação
    cursor_preparacao = conexao_preparacao.cursor()

    #Cria a tabela necessaria para que o cliente possa ser encontrado
    cursor_preparacao.execute(
        """
        CREATE TABLE clientes (
        id INTEGER PRIMARY KEY
        )
    """
    )

    #O cliente precisa existir para a função avançar até a busca do produto
    cursor_preparacao.execute(
        """ INSERT INTO clientes (id) VALUES (?)""",
                              (1,)
    )


    #A tabela existe, mas fica vazia para representar um produto inexistente
    cursor_preparacao.execute(
    """
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL
    )
    """
    )

    #Grava as tabelas e os clientes no banco temporário
    conexao_preparacao.commit()

    # Encerra a conexão usada apenas para o cenario do teste
    conexao_preparacao.close()

    # Abre uma nova conexão com o banco temporário deste teste
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    # Faz registrar_venda() abrir o banco temporário deste teste.
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )

    # Tenta vender o produto 3, que não existe no banco temporário
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )

    # Confirma que a venda foi recusada
    assert resultado["sucesso"] is False

    # Confirma que a função identificou o produto inexistente
    assert resultado["erro"] == "Produto não encontrado."






def test_registrar_venda_rejeita_produto_inativo(monkeypatch, tmp_path):
    #Define o banco temporário exclusivo deste teste.
    caminho_banco_teste = tmp_path / "teste_produto_inativo.db"

    #Abre o banco temporário para montar o cenário do teste
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    #Executara os comandos SQL usados para preparar este cenário
    cursor_preparacao = conexao_preparacao.cursor()

    #Cria a tabela necessaria para que o cliente seja encontrado
    cursor_preparacao.execute(
        """
        CREATE TABLE clientes (
        id INTEGER PRIMARY KEY
        )
        """
    )

    #O cliente precisa existir para a função chegar até o produto
    cursor_preparacao.execute(
        """INSERT INTO clientes (id) VALUES (?)""",
        (1,)
    )

    #Cria a tabela necessaria para armazenar o produto inativo
    cursor_preparacao.execute(
        """
        CREATE TABLE produtos (
        id INTEGER PRIMARY KEY,
        preco REAL NOT NULL,
        estoque INTEGER NOT NULL,
        ativo INTEGER NOT NULL
        )
        """
    )


    #Produto existente, com preço e estoque válidos, mas inativo
    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 25.00, 10, 0)
    )

    #Confirma as tabelas e os dados usados para este teste
    conexao_preparacao.commit()

    #Encerra a conexão usada para montar o cenário
    conexao_preparacao.close()


    #Abre uma nova conexão com o banco temporário deste teste
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)

    #Faz registrar_venda() usar o banco temporário deste teste
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )

    #Tenta registrar uma venda usando produto inativo
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )

    #Confirma que a venda foi recusada
    assert resultado["sucesso"] is False

    #Confirma que o produto inativo foi o motivo da recusa
    assert resultado["erro"] == "Produto inativo."






def test_registrar_venda_rejeita_preco_zero(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "teste_preco_zero.db"


    conexao_preparacao = sqlite3.connect(caminho_banco_teste)


    cursor_preparacao = conexao_preparacao.cursor()


    cursor_preparacao.execute(
        """
        CREATE TABLE clientes (
        id INTEGER PRIMARY KEY
        )
        """
    )


    cursor_preparacao.execute(
        """INSERT INTO clientes (id) VALUES (?)""",
        (1,)
    )


    cursor_preparacao.execute(
        """
        CREATE TABLE produtos (
        id INTEGER PRIMARY KEY,
        preco REAL NOT NULL,
        estoque INTEGER NOT NULL,
        ativo INTEGER NOT NULL
        )
        """
    )


    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 0, 10, 1)
    )


    conexao_preparacao.commit()


    conexao_preparacao.close()


    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )


    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )



    assert resultado["sucesso"] is False

    assert resultado["erro"] == "O produto possui um preço inválido."






def test_registrar_venda_rejeita_estoque_insuficiente(monkeypatch, tmp_path):
    #Define o arquivo exclusivo do banco deste teste
    caminho_banco_teste = tmp_path / "teste_estoque_insuficiente.db"

    #Abre o banco temporário para montar o cenário de estoque insuficiente.
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    #Executara os comandos SQL
    cursor_preparacao = conexao_preparacao.cursor()

    #Cria a tabela clientes com o cliente para ser encontrado
    cursor_preparacao.execute(
        """
        CREATE TABLE clientes (
         id INTEGER PRIMARY KEY
        )
        """
    )

    #Insere na tabela clientes o cliente_id 1
    cursor_preparacao.execute(
        """ INSERT INTO clientes (id) VALUES (?)""",
        (1,)
    )

    #Cria a tabela produtos
    cursor_preparacao.execute(
        """
        CREATE TABLE produtos (
        id INTEGER PRIMARY KEY,
        preco REAL NOT NULL,
        estoque INTEGER NOT NULL,
        ativo INTEGER NOT NULL
        )
        """
    )


    #Insere na tabela produtos os dados necessarios para o teste com o estoque insuficiente
    cursor_preparacao.execute(
        """ INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 25.00, 1, 1)
    )


    #Salva as tabelas e dados criados para este cenario de teste
    conexao_preparacao.commit()


    #Fecha a conexão criada para preparar o teste
    conexao_preparacao.close()


    #Abre uma nova conexão com o banco preparado acima
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)

    #Substitui o banco original pelo temporario conectar_banco_teste
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )

    #Faz o pedido (quantidade) maior que o estoque do produto
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )

    #Confirma que a venda foi recusada
    assert resultado["sucesso"] is False

    #Exibe mensagem de erro corretamente e confirma a quantidade disponível no estoque
    assert resultado["erro"] == "Estoque insuficiente. Disponível: 1."







def test_registrar_venda_aceita_quantidade_igual_ao_estoque(monkeypatch, tmp_path):
    #Define o banco temporário exclusivo deste teste
    caminho_banco_teste = tmp_path / "teste_estoque_exato.db"

    #Abre o banco temporário para manter o cenário de estoque exato
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    #Cria o cursor dos comandos SQL deste banco temporário
    cursor_preparacao = conexao_preparacao.cursor()

    #Cria a tabela clientes necessaria para teste
    cursor_preparacao.execute(
        """
        CREATE TABLE clientes (
        id INTEGER PRIMARY KEY
        )
        """
    )


    #Adiciona o cliente id 1 na tabela clientes para seguir com o teste
    cursor_preparacao.execute(
        """ INSERT INTO clientes (id) VALUES (?)""",
        (1,)
    )


    #Cria a tabela produtos com os dados necessarios para o teste
    cursor_preparacao.execute(
        """
        CREATE TABLE produtos (
        id INTEGER PRIMARY KEY,
        preco REAL NOT NULL,
        estoque INTEGER NOT NULL,
        ativo INTEGER NOT NULL
        )
        """
    )

    #Adiciona na tabela produtos dados como o estoque 10 para o teste de estoque exato
    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 25.00, 2, 1)
    )

    #A venda deve ser concluida, então precisamos da tabela vendas
    cursor_preparacao.execute(
        """
        CREATE TABLE vendas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        produto_id INTEGER NOT NULL,
        quantidade INTEGER NOT NULL,
        valor_unitario REAL NOT NULL,
        valor_total REAL NOT NULL,
        data_hora TEXT NOT NULL
        )
        """
    )


    conexao_preparacao.commit()


    conexao_preparacao.close()




    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )


    monkeypatch.setattr(
        vendas,
        "registrar_log",
        lambda mensagem: None
    )



    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )


    assert resultado["sucesso"] is True

    #Abre uma conexão apenas para verificar como o banco ficou após a venda
    conexao = sqlite3.connect(caminho_banco_teste)

    #Consulta o estoque do produto depois da venda
    produto_salvo = conexao.execute(
        """SELECT estoque FROM produtos WHERE id = ?""",
        (3,)
    ).fetchone()

    #Confirma que a consulta encontrou o produto
    assert produto_salvo is not None

    #Confirma que o estoque final do produto é igual a zero
    assert produto_salvo[0] == 0


    venda_salva = conexao.execute(
        """SELECT id FROM vendas WHERE id = ?""",
        (resultado["venda_id"],)
    ).fetchone()

    #Confirma que a venda id foi realmente encontrada no banco
    assert venda_salva is not None


    conexao.close()





def test_registrar_venda_trata_erro_de_banco(monkeypatch):
    #Simula uma falha ao tentar abrir o banco
    def conectar_banco_com_erro():
        raise sqlite3.Error("Falha simulada no banco")


    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_com_erro
    )

    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )



    assert resultado["sucesso"] is False


    assert resultado["erro"] == (
        "Não foi possível registrar a venda devido a um erro no banco."
    )



# Fase 1 - PREPARAR o cenario para o teste
#Função para testar se registrar venda rejeita corretamente produto inativo
def test_registrar_venda_rejeita_produto_inativo_revisao(monkeypatch, tmp_path):
    #Criamos o caminho do banco temporário
    caminho_banco_teste = tmp_path / "teste_produto_inativo.db"

    #Criamos a conexão preparação exclusiva para este teste
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    #Criamos o cursor de preparação exclusivo para executar os comando SQL para o teste
    cursor_preparacao = conexao_preparacao.cursor()

    # Cria a tabela clientes com id necessario para o teste
    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """)

    # Adiciona na tabela clientes o id necessario para o teste
    cursor_preparacao.execute(
        """INSERT INTO clientes (id)
        VALUES (?)""",
        (1,)
    )

    # Cria a tabela produtos necessaria para o teste
    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL
    )
    """)


    # Adiciona os dados necessarios para o teste com ativo igual a zero na tabela produtos
    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 25.00, 10, 0)
    )


    #Salva as tabelas e dados necessarios para o teste
    conexao_preparacao.commit()

    # Fecha a conexão de preparação para o teste
    conexao_preparacao.close()


    # Fase 2 - ISOLAR o acesso ao banco original

    # Abre uma nova conexão com o banco temporário de teste
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)

    #Faz a substituição temporária da funçao que abre a conexão
    # registrar_venda() passa a abrir o banco temporário durante o teste
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )

    # Fase 3 - EXECUTAR

    #Chamamos a função registrar_venda() usando o banco temporario para o teste
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )


    #Fase 4 - Verificar

    # registrar_venda() rejeita vender produto inativo corretamente
    assert resultado["sucesso"] is False

    # registrar_venda() exibe mensagem de erro corretamente
    assert resultado["erro"] == "Produto inativo."




# Fase 1 - PREPARAR o cenário
def test_registrar_venda_rejeita_preco_zero_revisao(monkeypatch, tmp_path):
    #Criamos o banco temporário e a variavel para armazenar o caminho
    caminho_banco_teste = tmp_path / "teste_preco_zero.db"

    #Criamos a conexao_preparacao com o banco temporário
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)


    #Criamos o cursor_preparacao que executara os comandos SQL deste banco de teste
    cursor_preparacao = conexao_preparacao.cursor()

    #Cria a tabela clientes necessaria para o teste
    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """)

    #Adiciona na tabela clientes o id 1
    cursor_preparacao.execute(
        """INSERT INTO clientes (id)
        VALUES (?)""",
        (1,)
    )

    #Cria a tabela produtos necessaria para o teste
    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL
    )
    """)


    #Adiciona os dados necessarios para o teste na tabela produtos
    #Preço adicionado na tabela produtos como zero para o teste
    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 0.00, 10, 1)
    )

    #Salva os dados e tabelas do banco temporário
    conexao_preparacao.commit()

    #Fecha a conexao_preparacao
    conexao_preparacao.close()


    # Fase 2 - ISOLAR o teste do banco de dados real
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    #Substitui a conexão com o banco real pelo temporário durante o teste
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )


    # Fase 3 - EXECUTAR
    #Chama a função registrar_venda()
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )

    # Fase 4 - VERIFICAR
    # registrar_venda() rejeita vender produto com preço inválido corretamente
    assert resultado["sucesso"] is False

    #registrar_venda() exibe corretamente a mensagem de erro
    assert resultado["erro"] == "O produto possui um preço inválido."




# Fase 1 - PREPARAR
def test_registrar_venda_rejeita_estoque_insuficiente_revisao(monkeypatch, tmp_path):

    #Cria banco temporário para o teste e sua variavel para armazenar o caminho
    caminho_banco_teste = tmp_path / "test_estoque_insuficiente.db"

    #Cria a conexao_preparacao temporária com o banco
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    #Cria o cursor_preparacao que executará os comandos SQL no banco temporário
    cursor_preparacao = conexao_preparacao.cursor()

    #Cria a tabela clientes com os dados necessarios para o teste
    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """)


    #Adiciona o id 1 na tabela clientes para registrar_venda() seguir com o teste
    cursor_preparacao.execute(
        """INSERT INTO clientes (id)
        VALUES (?)""",
        (1,)
    )


    #Cria a tabela produtos com os dados necessarios para o teste
    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL
    )
    """)

    #Adiciona os dados necessarios para o teste como estoque insuficiente na tabela produtos
    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 25.00, 1, 1)
    )


    cursor_preparacao.execute("""
    CREATE TABLE vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    valor_unitario REAL NOT NULL,
    valor_total REAL NOT NULL,
    data_hora TEXT NOT NULL
    )
    """)

    #Salva os dados no banco temporário exclusivo para testes
    conexao_preparacao.commit()


    #Fecha a conexão com o banco temporário
    conexao_preparacao.close()



    # Fase 2 - ISOLAR
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)

    # Faz a substituição temporária da função de conexão original conectar_banco()...
    # por conectar_banco_teste
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )



    # Fase 3 - EXECUTAR
    #Chama a função registrar_venda()
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )


    # Fase 4 - VERIFICAR

    #Confirma que registrar_venda() rejeita vender produto com estoque menor que o pedido
    assert resultado["sucesso"] is False

    #Confirma que registrar_venda() exibe mensagem de erro corretamente
    assert resultado["erro"] == "Estoque insuficiente. Disponível: 1."

    #Cria uma nova conexão com o banco temporário
    conexao_verificacao = sqlite3.connect(caminho_banco_teste)


    #Cria cursor para executar os novos comandos SQL desta conexão temporária
    cursor_verificacao = conexao_verificacao.cursor()


    #Busca e conta todas as linhas da tabela vendas
    cursor_verificacao.execute("""
    SELECT COUNT(*)
    FROM vendas
    """)

    #Usa fetchone()[0] com index zero para pegar o resultado da busca dentro da tupla retornada
    #Armazena o resultado na variavel quantidade_vendas
    quantidade_vendas = cursor_verificacao.fetchone()[0]

    #Confirma que registrar_venda() não vendeu nada
    assert quantidade_vendas == 0

    #Busca o estoque do produto_id na tabela produtos
    cursor_verificacao.execute("""
    SELECT estoque
    FROM produtos
    WHERE id = ?
    """, (3,))

    #Variavel que armazena o resultado da consulta ao banco
    produto_salvo = cursor_verificacao.fetchone()

    #Confirma que produto foi encontrado no banco
    assert produto_salvo is not None

    #Confirma que o estoque permanece o mesmo
    assert produto_salvo[0] == 1

    #Encerra a conexao_verificacao
    conexao_verificacao.close()


# Fase 1 - PREPARAR
def test_registrar_venda_com_sucesso_revisao(monkeypatch, tmp_path):

    #Cria o banco temporário
    caminho_banco_teste = tmp_path / "test_venda_registrada_com_sucesso.db"

    #Cria a conexao_preparacao com o banco temporário
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    #Executa os comandos SQL no banco temporário
    cursor_preparacao = conexao_preparacao.cursor()

    # Cria a tabela clientes
    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """)

    # Adiciona o id na tabela clientes necessario para o teste
    cursor_preparacao.execute(
        """INSERT INTO clientes (id)
        VALUES (?)""",
        (1,)
    )

    #Cria a tabela produtos
    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL
    )
    """)

    # Adiciona na tabela produtos os dados necessarios para o teste
    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 30.00, 10, 1)
    )

    #Cria a tabela vendas
    cursor_preparacao.execute("""
    CREATE TABLE vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    valor_unitario REAL NOT NULL,
    valor_total REAL NOT NULL,
    data_hora TEXT NOT NULL
    )
    """)

    #Salva os dados e tabelas criadas para o banco temporário
    conexao_preparacao.commit()

    #Fecha a conexão com o banco temporário
    conexao_preparacao.close()



    # Fase 2 - ISOLAR
    #Abre uma nova conexão com o banco temporário de teste
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)

    #Substitui temporaríamente a função de conexão original pela temporária
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )

    #Substitui temporaríamente a função de registrar_log() por uma função falsa
    #que recebe a mensagem, não grava nenhum log e retorna None
    monkeypatch.setattr(
        vendas,
        "registrar_log",
        lambda mensagem: None
    )



    # Fase 3 - EXECUTAR
    #chama a função registrar_venda()
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )



    # Fase 4 - VERIFICAR

    #Confirma venda bem sucedida
    assert resultado["sucesso"] is True

    #Confirma o dado retornado cliente_id
    assert resultado["cliente_id"] == 1

    #Confirma o produto_id retornado
    assert resultado["produto_id"] == 3

    #Confirma a quantidade retornada
    assert resultado["quantidade"] == 2

    #Confirma o valor_unitario retornado
    assert resultado["valor_unitario"] == 30.00

    #Confirma o valor_total retornado
    assert resultado["valor_total"] == 60.00

    #Verifica que o dado retornado de venda_id é int e maior que zero
    assert isinstance(resultado["venda_id"], int) and resultado["venda_id"] > 0

    #Verifica que data_hora é uma str e não está vazia
    assert isinstance(resultado["data_hora"], str) and resultado["data_hora"] != ""

    #Abre uma nova conexão com o banco temporário para verificação
    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    #Cria o cursor que executara os comandos SQL para verificar o banco temporário
    cursor_verificacao = conexao_verificacao.cursor()

    #Busca o id da venda da tabela vendas
    cursor_verificacao.execute("""
    SELECT id
    FROM vendas
    WHERE id = ?
    """, (resultado["venda_id"],)
    )

    #Usa fetchone() para pegar o resultado da busca
    venda_salva = cursor_verificacao.fetchone()

    #Confirma que a busca de venda_salva encontrou algo
    assert venda_salva is not None

    #Confirma que o id da venda salva no banco é igual ao retornado pela função
    assert venda_salva[0] == resultado["venda_id"]

    #Busca o estoque do produto id = 3
    cursor_verificacao.execute("""
    SELECT estoque
    FROM produtos
    WHERE id = ?
    """, (resultado["produto_id"],))

    #Pega o resultado da busca do estoque
    produto_salvo = cursor_verificacao.fetchone()


    #Confirma que a busca retornou alguma coisa
    assert produto_salvo is not None

    #Confirma que o estoque inicial caiu de 10 para para o estoque final 8
    assert produto_salvo[0] == 8

    #Conta todas as linhas da tabela vendas para verificar se houve realmente uma venda
    cursor_verificacao.execute("""
    SELECT COUNT(*)
    FROM vendas
    """)

    #Pega o resultado da busca que deve retornar 1
    quantidade_vendas = cursor_verificacao.fetchone()[0]

    #Confirma a venda feita
    assert quantidade_vendas == 1

    #Fecha a conexão
    conexao_verificacao.close()






# Fase 1 - PREPARAR cenário
def test_registrar_venda_rejeita_produto_inexistente_revisao_2(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "test_produto_inexistente.db"


    conexao_preparacao = sqlite3.connect(caminho_banco_teste)


    cursor_preparacao = conexao_preparacao.cursor()


    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """)


    cursor_preparacao.execute(
        """INSERT INTO clientes (id)
        VALUES (?)""",
        (1,)
    )


    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL
    )
    """)




    conexao_preparacao.commit()


    conexao_preparacao.close()


    # Fase 2 - ISOLAR substituir temporáriamente a conexão original durante o teste
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)



    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )


    # Fase 3 - EXECUTAR chamar função registrar_venda()
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=99,
        quantidade=2
    )


    # Fase 4 - VERIFICAR
    assert resultado["sucesso"] is False


    assert resultado["erro"] == "Produto não encontrado."






# Fase 1 - PREPARAR cenário
def test_registrar_venda_aceita_quantidade_igual_estoque_revisao_2(monkeypatch, tmp_path):

    #Cria o banco temporário e uma variável para armazenar o caminho dele
    caminho_banco_teste = tmp_path / "teste_quantidade_igual_estoque.db"

    #Cria a conexão com o banco temporário
    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    #Cria o cursor que executara os comandos SQL no cenário de preparação
    cursor_preparacao = conexao_preparacao.cursor()

    #Cria a tabela clientes necessaria para o teste
    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """)


    #Adiciona o id do cliente na tabela clientes
    cursor_preparacao.execute(
        """INSERT INTO clientes (id)
        VALUES (?)""",
        (1,)
    )

    #Cria a tabela produtos
    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL
    )
    """)


    #Adiciona os dados necessarios mais o estoque igual a dois para o teste na tabela produtos
    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 25.00, 2, 1)
    )


    #Cria a tabela vendas necessaria
    cursor_preparacao.execute("""
    CREATE TABLE vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    valor_unitario REAL NOT NULL,
    valor_total REAL NOT NULL,
    data_hora TEXT NOT NULL
    )
    """)

    #Salvar dados do cenario
    conexao_preparacao.commit()

    #Fechar conexão do cenario
    conexao_preparacao.close()


    # Fase 2 - ISOLAR conectar_banco() mais registrar_log()
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)

    #Substituir temporariamente a função de conexão original conectar_banco()
    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )

    #Substituir registrar_log() por uma função falsa lambda onde mensagem não retorna Nada
    monkeypatch.setattr(
        vendas,
        "registrar_log",
        lambda mensagem: None
    )



    # Fase 3 - EXECUTAR chamar função registrar_venda()
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )


    # Fase 4 - VERIFICAR os dados retornados pela função mais o banco de dados
    assert resultado["sucesso"] is True

    assert resultado["cliente_id"] == 1

    assert resultado["produto_id"] == 3

    assert resultado["quantidade"] == 2

    assert resultado["valor_unitario"] == 25.00

    assert resultado["valor_total"] == 50.00

    assert resultado["data_hora"] != ""

    assert isinstance(resultado["data_hora"], str)


    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    cursor_verificacao = conexao_verificacao.cursor()


    cursor_verificacao.execute("""
    SELECT COUNT(*)
    FROM vendas
    """)

    quantidade_vendas = cursor_verificacao.fetchone()[0]


    assert quantidade_vendas == 1


    cursor_verificacao.execute("""
    SELECT id
    FROM vendas
    WHERE id = ?
    """, (resultado["venda_id"],))


    venda_salva = cursor_verificacao.fetchone()

    assert venda_salva is not None

    assert venda_salva[0] == resultado["venda_id"]


    cursor_verificacao.execute("""
    SELECT estoque
    FROM produtos
    WHERE id = ?
    """, (resultado["produto_id"],))

    produto_salvo = cursor_verificacao.fetchone()


    assert produto_salvo is not None


    assert produto_salvo[0] == 0


    assert isinstance(produto_salvo[0], int)



    conexao_verificacao.close()






# Fase 1 - PREPARAR cenario
def test_registrar_venda_mantem_venda_quando_log_falha_revisao(monkeypatch, tmp_path):


    caminho_banco_teste = tmp_path / "test_venda_bem_sucedida_com_falha_no_log.db"


    conexao_preparacao = sqlite3.connect(caminho_banco_teste)


    cursor_preparacao = conexao_preparacao.cursor()


    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """)


    cursor_preparacao.execute(
        """INSERT INTO clientes (id)
        VALUES (?)""",
        (1,)
    )


    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL
    )
    """)


    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 25.00, 3, 1)
    )


    cursor_preparacao.execute("""
    CREATE TABLE vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    valor_unitario REAL NOT NULL,
    valor_total REAL NOT NULL,
    data_hora TEXT NOT NULL
    )
    """)


    conexao_preparacao.commit()

    conexao_preparacao.close()



    # Fase 2 - ISOLAR
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)


    def registrar_log_falha(mensagem):
        raise OSError("Aviso: a venda foi realizada com sucesso, "
                "mas houve uma falha ao gravar o log.")



    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )


    monkeypatch.setattr(
        vendas,
        "registrar_log",
        registrar_log_falha
    )


    # Fase 3 - EXECUTAR chamar
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )


    # Fase 4 - VERIFICAR
    assert resultado["sucesso"] is True


    assert isinstance(resultado["venda_id"], int) and resultado["venda_id"] > 0

    assert resultado["cliente_id"] == 1

    assert resultado["produto_id"] == 3

    assert resultado["quantidade"] == 2

    assert resultado["valor_unitario"] == 25.00

    assert resultado["valor_total"] == 50.00

    assert isinstance(resultado["data_hora"], str) and resultado["data_hora"] != ""


    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    cursor_verificacao = conexao_verificacao.cursor()


    cursor_verificacao.execute("""
    SELECT COUNT(*)
    FROM vendas
    """)

    quantidade_vendas = cursor_verificacao.fetchone()


    assert quantidade_vendas is not None

    assert quantidade_vendas[0] == 1



    cursor_verificacao.execute("""
    SELECT id
    FROM vendas
    WHERE id = ?
    """, (resultado["venda_id"],))


    venda_salva = cursor_verificacao.fetchone()


    assert venda_salva is not None

    assert venda_salva[0] == resultado["venda_id"]



    cursor_verificacao.execute("""
    SELECT estoque
    FROM produtos
    WHERE id = ?
    """,(resultado["produto_id"],))

    produto_salvo = cursor_verificacao.fetchone()


    assert produto_salvo is not None

    assert produto_salvo[0] == 1

    assert isinstance(produto_salvo[0], int) and produto_salvo[0] > 0


    conexao_verificacao.close()






# Fase 1 - PREPARAR
def test_registrar_venda_faz_rollback_quando_update_falha(monkeypatch, tmp_path):


    caminho_banco_teste = tmp_path / "test_rollback_quando_update_falha.db"


    conexao_preparacao = sqlite3.connect(caminho_banco_teste)

    cursor_preparacao = conexao_preparacao.cursor()


    cursor_preparacao.execute("""
    CREATE TABLE clientes (
    id INTEGER PRIMARY KEY
    )
    """)


    cursor_preparacao.execute(
        """INSERT INTO clientes (id)
        VALUES (?)""",
        (1,)
    )


    cursor_preparacao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL,
    ativo INTEGER NOT NULL
    )
    """)


    cursor_preparacao.execute(
        """INSERT INTO produtos (id, preco, estoque, ativo)
        VALUES (?, ?, ?, ?)""",
        (3, 25.00, 10, 1)
    )


    cursor_preparacao.execute("""
    CREATE TABLE vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    valor_unitario REAL NOT NULL,
    valor_total REAL NOT NULL,
    data_hora TEXT NOT NULL
    )
    """)



    cursor_preparacao.execute("""
    CREATE TRIGGER falhar_update_produtos
    BEFORE UPDATE ON produtos
    BEGIN
      SELECT RAISE(ABORT, 'falha simulada no UPDATE');
    END;
    """)


    conexao_preparacao.commit()


    conexao_preparacao.close()

    # Fase 2 - ISOLAR
    def conectar_banco_teste():
        return sqlite3.connect(caminho_banco_teste)



    monkeypatch.setattr(
        vendas,
        "conectar_banco",
        conectar_banco_teste
    )



    # Fase 3 - EXECUTAR
    resultado = registrar_venda(
        cliente_id=1,
        produto_id=3,
        quantidade=2
    )



    # Fase 4 - VERIFICAR
    assert resultado["sucesso"] is False

    assert resultado["erro"] == "Não foi possível registrar a venda devido a um erro no banco."


    conexao_verificacao = sqlite3.connect(caminho_banco_teste)

    cursor_verificacao = conexao_verificacao.cursor()


    cursor_verificacao.execute("""
    SELECT COUNT(*)
    FROM vendas
    """)


    quantidade_vendas = cursor_verificacao.fetchone()[0]


    assert quantidade_vendas == 0


    cursor_verificacao.execute("""
    SELECT estoque
    FROM produtos
    WHERE id = ?
    """, (3,))


    produto_salvo = cursor_verificacao.fetchone()


    assert produto_salvo is not None


    assert produto_salvo[0] == 10


    conexao_verificacao.close()