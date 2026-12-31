import psycopg
import sqlite3
import sistema_crud.produtos as produtos
from fastapi.testclient import TestClient
from sistema_crud.api import app
from decimal import Decimal

client = TestClient(app)

def test_rota_api_criar_produto_postgres_campo_estoque_ausente_vira_valor_padrao_igual_a_zero(monkeypatch):

    def funcao_fake(nome, preco, estoque):

        assert nome == "Notebook"

        assert preco == Decimal("1500.0")

        assert estoque == 0

        return {"sucesso": True, "mensagem": "Produto cadastrado com sucesso."}



    monkeypatch.setattr(
        produtos,
        "criar_produto_postgres",
        funcao_fake
    )

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "Notebook", "preco": 1500.0})

    assert resposta.status_code == 201

    assert resposta.json()["sucesso"] is True

    assert resposta.json()["mensagem"] == "Produto cadastrado com sucesso."

def test_rota_api_criar_produto_postgres_pydantic_rejeita_campo_nome_obrigatorio_ausente():

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"preco": 1500.0, "estoque": 10})

    assert resposta.status_code == 422

    assert resposta.json()["detail"][0]["type"] == "missing"

    assert resposta.json()["detail"][0]["loc"] == ["body", "nome"]

def test_rota_api_criar_produto_postgres_pydantic_aceita_estoque_igual_a_zero(monkeypatch):

    monkeypatch.setattr(
        produtos,
        "criar_produto_postgres",
        lambda nome, preco, estoque: {"sucesso": True, "mensagem": "Produto cadastrado com sucesso."}
    )

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "Notebook", "preco": 1500.0, "estoque": 0})

    assert resposta.status_code == 201

    assert resposta.json()["sucesso"] is True

    assert resposta.json()["mensagem"] == "Produto cadastrado com sucesso."

def test_rota_api_criar_produto_postgres_pydantic_rejeita_preco_igual_a_zero():

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "Notebook", "preco": 0, "estoque": 10})

    assert resposta.status_code == 422

    assert resposta.json()["detail"][0]["type"] == "greater_than"

    assert resposta.json()["detail"][0]["loc"] == ["body", "preco"]

def test_rota_api_pydantic_criar_produto_postgres_rejeita_preco_com_mais_de_10_algarismos():

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "Notebook", "preco": 123456789.12, "estoque": 10})

    assert resposta.status_code == 422

    assert resposta.json()["detail"][0]["type"] == "decimal_max_digits"

    assert resposta.json()["detail"][0]["loc"] == ["body", "preco"]

def test_rota_api_criar_produto_postgres_pydantic_rejeita_preco_com_mais_de_duas_casas_decimais():

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "Notebook", "preco": 1500.005, "estoque": 10})

    assert resposta.status_code == 422

    assert resposta.json()["detail"][0]["type"] == "decimal_max_places"

    assert resposta.json()["detail"][0]["loc"] == ["body", "preco"]

def test_rota_api_pydantic_criar_produto_postgres_rejeita_nome_com_mais_de_50_caracteres():

    nome_longo = "a" * 51

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": nome_longo, "preco": 1500.0, "estoque": 10})

    assert resposta.status_code == 422

    assert resposta.json()["detail"][0]["type"] == "string_too_long"

    assert resposta.json()["detail"][0]["loc"] == ["body", "nome"]

def test_rota_api_criar_produto_postgres_pydantic_rejeita_nome_vazio():

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "", "preco": 1500.0, "estoque": 10})

    assert resposta.status_code == 422

    assert resposta.json()["detail"][0]["type"] == "string_too_short"

    assert resposta.json()["detail"][0]["loc"] == ["body", "nome"]


def test_rota_api_criar_produto_postgres_rejeita_estoque_negativo():

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "Notebook", "preco": 1500.0, "estoque": -10})

    assert resposta.status_code == 422

    assert resposta.json()["detail"][0]["type"] == "greater_than_equal"

    assert resposta.json()["detail"][0]["loc"] == ["body", "estoque"]


def test_rota_api_criar_produto_postgres_rejeita_preco_negativo_corretamente():

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "Notebook", "preco": -1500.0, "estoque": 10})

    assert resposta.status_code == 422

    assert resposta.json()["detail"][0]["type"] == "greater_than"

    assert resposta.json()["detail"][0]["loc"] == ["body", "preco"]

def test_rota_api_criar_produto_postgres_retorna_erro_desconhecido_corretamente(monkeypatch):

    monkeypatch.setattr(
        produtos,
        "criar_produto_postgres",
        lambda nome, preco, estoque: {"sucesso": False, "erro": "Erro desconhecido no servidor."}
    )

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "Notebook", "preco": 1500.0, "estoque": 10})

    assert resposta.status_code == 500

    assert resposta.json()["detail"] == "Erro no servidor."

def test_rota_api_erro_de_validacao_na_entrada_da_funcao_criar_produto_postgres(monkeypatch):

    monkeypatch.setattr(
        produtos,
        "criar_produto_postgres",
        lambda nome, preco, estoque: {"sucesso": False, "erro": "O nome do produto não pode estar vazio."}
    )

    resposta = client.post("/produtos/postgres/criar_produto", json={"nome": "   ", "preco": 1500.0, "estoque": 10})

    assert resposta.status_code == 422

    assert resposta.json()["detail"] == "O nome do produto não pode estar vazio."


def test_rota_api_responde_corretamente_ao_erro_no_banco_da_funcao_criar_produto_postgres(monkeypatch):

    monkeypatch.setattr(
        produtos,
        "criar_produto_postgres",
        lambda nome, preco, estoque: {
                                      "sucesso": False,
                                      "erro": "Erro ao cadastrar produto no banco de dados."
        }
    )

    resposta = client.post("/produtos/postgres/criar_produto",
                          json={"nome": "Notebook", "preco": 1500.0, "estoque": 10})

    assert resposta.status_code == 500

    assert resposta.json()["detail"] == "Erro ao cadastrar produto no banco de dados."

def test_rota_api_criar_produto_postgres_com_sucesso(monkeypatch):

    def funcao_fake(nome, preco, estoque):
        return {"sucesso": True, "mensagem": "Produto cadastrado com sucesso."}

    monkeypatch.setattr(
        produtos,
        "criar_produto_postgres",
        funcao_fake
    )

    resposta = client.post("/produtos/postgres/criar_produto",
                           json={"nome": "Notebook", "preco": 1500.0, "estoque": 10})

    assert resposta.status_code == 201

    assert resposta.json()["sucesso"] is True

    assert resposta.json()["mensagem"] == "Produto cadastrado com sucesso."

def test_api_desativar_produto_postgres_id_invalido():

    resposta = client.patch("/produtos/postgres/0/desativar")

    resposta_negativa = client.patch("/produtos/postgres/-1/desativar")

    resposta_string = client.patch("/produtos/postgres/abc/desativar")

    assert resposta.status_code == 422

    assert resposta_negativa.status_code == 422

    assert resposta_string.status_code == 422

def test_api_desativar_produto_postgres_erro_inesperado(monkeypatch):

    resultado_falso = {"sucesso": False, "erro": "Erro inesperado."}

    monkeypatch.setattr(
        produtos,
        "remover_produto_ativo_postgres",
        lambda produto_id: resultado_falso
    )

    resposta = client.patch("/produtos/postgres/3/desativar")

    assert resposta.status_code == 500

    assert resposta.json()["detail"] == "Erro inesperado."

def test_api_desativar_produto_postgres_rowcount_zero(monkeypatch):

    resultado_falso = {"sucesso": False, "erro": "O produto não pôde ser desativado por erro no banco."}

    monkeypatch.setattr(
        produtos,
        "remover_produto_ativo_postgres",
        lambda produto_id: resultado_falso
    )

    resposta = client.patch("/produtos/postgres/3/desativar")

    assert resposta.status_code == 500

    assert resposta.json()["detail"] == "O produto não pôde ser desativado por erro no banco."

def test_api_desativar_produto_postgres_erro_banco(monkeypatch):

    resultado_falso = {"sucesso": False, "erro": "Erro no banco."}

    monkeypatch.setattr(
        produtos,
        "remover_produto_ativo_postgres",
        lambda produto_id: resultado_falso
    )

    resposta = client.patch("/produtos/postgres/3/desativar")

    assert resposta.status_code == 500

    assert resposta.json()["detail"] == "Erro no banco."

def test_api_desativar_produto_postgres_ja_inativo(monkeypatch):

    resultado_falso = {"sucesso": False, "erro": "O produto já está inativo."}

    monkeypatch.setattr(
        produtos,
        "remover_produto_ativo_postgres",
        lambda produto_id: resultado_falso
    )

    resposta = client.patch("/produtos/postgres/3/desativar")

    assert resposta.status_code == 409

    assert resposta.json()["detail"] == "O produto já está inativo."

def test_api_desativar_produto_postgres_inexistente(monkeypatch):

    resultado_falso = {"sucesso": False, "erro": "O produto não foi encontrado."}

    monkeypatch.setattr(
        produtos,
        "remover_produto_ativo_postgres",
        lambda produto_id: resultado_falso
    )

    resposta = client.patch("/produtos/postgres/999/desativar")

    assert resposta.status_code == 404

    assert resposta.json()["detail"] == "O produto não foi encontrado."

def test_api_desativar_produto_postgres_sucesso(monkeypatch):

    resultado_falso = {"sucesso": True, "produto_id": 3, "nome": "Notebook"}

    monkeypatch.setattr(
        produtos,
        "remover_produto_ativo_postgres",
        lambda produto_id: resultado_falso
    )

    resposta = client.patch("/produtos/postgres/3/desativar")

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["sucesso"] is True

    assert dados["produto_id"] == 3

    assert dados["nome"] == "Notebook"

def test_listar_produtos_postgres_lista_vazia(monkeypatch):

    def simular_lista_vazia():
        return []

    monkeypatch.setattr(
        produtos,
        "listar_produtos_postgres",
        simular_lista_vazia
    )

    resposta = client.get("/produtos/postgres")

    assert resposta.status_code == 200

    assert resposta.json() == []

def test_listar_produtos_postgres_sucesso(monkeypatch):

    def simular_sucesso():
        return [{"id": 1, "nome": "Mouse", "preco": 50.0, "estoque": 10, "ativo": True}]

    monkeypatch.setattr(
        produtos,
        "listar_produtos_postgres",
        simular_sucesso
    )

    resposta = client.get("/produtos/postgres")

    assert resposta.status_code == 200

    assert resposta.json()[0]["nome"] == "Mouse"

    assert resposta.json()[0]["estoque"] == 10

def test_listar_produtos_postgres_erro_500(monkeypatch):

    def simular_erro():
        raise psycopg.OperationalError("Falha simulada no banco.")

    monkeypatch.setattr(
        produtos,
        "listar_produtos_postgres",
        simular_erro
    )

    resposta = client.get("/produtos/postgres")

    assert resposta.status_code == 500

    assert resposta.json()['detail'] == "Erro interno ao consultar produtos no PostgreSQL."

def test_inicio():

    resposta = client.get("/")

    assert resposta.status_code == 200
    assert resposta.json() == {"mensagem": "API funcionando"}




def test_remover_produto_id_invalido():

    resposta = client.delete("/produtos/0")

    assert resposta.status_code == 422

    dados = resposta.json()

    assert dados["detail"][0]["type"] == "greater_than"



def test_remover_produto_nao_encontrado():

    resposta = client.delete("/produtos/999999")

    assert resposta.status_code == 404

    assert resposta.json() == {
        "detail": "O produto não foi encontrado."
    }



def test_criar_produto(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "teste_criar_produto.db"


    def conectar_banco_teste():
        conexao = sqlite3.connect(caminho_banco_teste)

        conexao.row_factory = sqlite3.Row

        return conexao

    conexao = conectar_banco_teste()

    conexao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL
    )
    """)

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

    resposta = client.post("/produtos", json={
        "nome": "Produto Teste API",
        "preco": 177.0,
        "estoque": 100
    })


    assert resposta.status_code == 201

    dados = resposta.json()

    assert dados["sucesso"] is True

    assert dados["nome"] == "Produto Teste Api"

    assert dados["preco"] == 177.0

    assert dados["estoque"] == 100

    assert dados["produto_id"] > 0

    conexao = conectar_banco_teste()

    produto = conexao.execute("""
    SELECT id
    FROM produtos
    WHERE id = ?
    """, (dados["produto_id"],))

    id_encontrado = produto.fetchone()

    assert id_encontrado is not None

    assert id_encontrado["id"] == dados["produto_id"]

    conexao.close()






def test_criar_produto_duplicado(monkeypatch, tmp_path):

    caminho_banco_teste = tmp_path / "teste_produto_duplicado.db"

    def conectar_banco_teste():

        conexao = sqlite3.connect(caminho_banco_teste)
        conexao.row_factory = sqlite3.Row
        return conexao


    conexao = conectar_banco_teste()

    conexao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE,
    preco REAL NOT NULL,
    estoque INTEGER NOT NULL
    )
    """)

    conexao.execute(
        """INSERT INTO produtos (nome, preco, estoque)
        VALUES (?, ?, ?)""", ("Produto Duplicado", 100.0, 10)
    )

    conexao.commit()

    conexao.close()


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )


    resposta = client.post("/produtos", json={
        "nome": "Produto Duplicado",
        "preco": 150.0,
        "estoque": 20
    })


    assert resposta.status_code == 409

    assert resposta.json() == {"detail": "Já existe um produto com esse nome."}

    conexao = conectar_banco_teste()

    quantidade = conexao.execute("""
    SELECT COUNT(*)
    FROM produtos
    WHERE nome = ?
    """, ("Produto Duplicado",)
    ).fetchone()

    assert quantidade[0] == 1

    conexao.close()







def test_remover_produto_com_sucesso(monkeypatch, tmp_path):

    #PREPARAR
    caminho_banco_teste = tmp_path / "teste_remover_produto_com_sucesso.db"


    #PROVER
    def conectar_banco_teste():

        conexao = sqlite3.connect(caminho_banco_teste)
        conexao.row_factory = sqlite3.Row

        return conexao

    #POPULAR
    conexao = conectar_banco_teste()

    conexao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    ativo INTEGER NOT NULL DEFAULT 1
    )
    """)


    cursor = conexao.execute(
        """INSERT INTO produtos (nome)
        VALUES (?)""", ("Moletom",)
    )


    id_do_moletom = cursor.lastrowid


    #PERSISTIR
    conexao.commit()

    conexao.close()


    #PATCHAR
    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )


    def registrar_log_test(mensagem):
        pass


    monkeypatch.setattr(
        produtos,
        "registrar_log",
        registrar_log_test
    )



    resposta = client.delete(f"/produtos/{id_do_moletom}")


    assert resposta.json()["sucesso"] is True

    assert resposta.status_code == 200

    assert resposta.json()["produto_id"] == id_do_moletom

    assert resposta.json()["nome"] == "Moletom"


    conexao_verificacao = conectar_banco_teste()

    status_produto_encontrado = conexao_verificacao.execute("""
    SELECT id, ativo
    FROM produtos
    WHERE id = ?
    """, (resposta.json()["produto_id"],)
    ).fetchone()


    assert status_produto_encontrado is not None

    assert status_produto_encontrado['ativo'] == 0

    conexao_verificacao.close()








def test_atualizar_preco_com_sucesso(monkeypatch, tmp_path):

    #PREPARAR
    caminho_banco_teste = tmp_path / "teste_atualizar_preco_com_sucesso.db"


    #PROVER
    def conectar_banco_teste():

        conexao = sqlite3.connect(caminho_banco_teste)
        conexao.row_factory = sqlite3.Row

        return conexao


    #POPULAR
    conexao = conectar_banco_teste()


    conexao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    preco REAL NOT NULL
    )
    """)

    conexao.execute("""CREATE TABLE historico_precos (
    produto_id INTEGER,
    preco_antigo REAL,
    novo_preco REAL,
    data_hora TEXT
    )
    """)


    conexao.execute(
        """INSERT INTO produtos (id, preco)
        VALUES (?, ?)""", (10, 890.50)
    )


    #PERSISTIR
    conexao.commit()

    conexao.close()


    #PATCHAR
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


    dado_atualizado = {
        "novo_preco": 950.90
    }


    resposta = client.patch("/produtos/10/preco", json=dado_atualizado)


    assert resposta.status_code == 200

    assert resposta.json()["sucesso"] is True

    assert resposta.json()["produto_id"] > 0

    assert resposta.json()["produto_id"] == 10

    assert resposta.json()["preco_antigo"] == 890.50

    assert resposta.json()["novo_preco"] == 950.90

    assert isinstance(resposta.json()["data_hora"], str)

    data_hora = resposta.json()["data_hora"]


    conexao_verificacao = conectar_banco_teste()

    cursor_verificacao = conexao_verificacao.cursor()

    preco = cursor_verificacao.execute("""
    SELECT preco
    FROM produtos
    WHERE id = ?
    """, (resposta.json()["produto_id"],)).fetchone()

    assert preco is not None


    assert resposta.json()["novo_preco"] == preco["preco"]


    historico_produto = cursor_verificacao.execute("""SELECT produto_id, preco_antigo, novo_preco, data_hora
                        FROM historico_precos
                        WHERE produto_id = ?
                        """, (resposta.json()["produto_id"],)).fetchone()


    assert historico_produto is not None

    assert historico_produto['preco_antigo'] == resposta.json()["preco_antigo"]

    assert historico_produto['novo_preco'] == resposta.json()["novo_preco"]

    assert historico_produto['data_hora'] == data_hora

    conexao_verificacao.close()






def test_atualizar_preco_igual_ao_atual(monkeypatch, tmp_path):

    #ARRANGE

    #PREPARAR
    caminho_banco_teste = tmp_path / "teste_atualizar_preco_igual_ao_atual.db"


    #PROVER
    def conectar_banco_teste():

        conexao = sqlite3.connect(caminho_banco_teste)
        conexao.row_factory = sqlite3.Row

        return conexao

    #POPULAR
    conexao = conectar_banco_teste()

    conexao.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    preco REAL NOT NULL
    )
    """)


    conexao.execute(
        """INSERT INTO produtos (id, preco)
        VALUES (?, ?)""", (12, 890.50)
    )

    #PERSISTIR
    conexao.commit()

    conexao.close()


    #PATCHAR
    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )


    #ACT

    dado_repetido = {
        "novo_preco": 890.50
    }


    resposta = client.patch("/produtos/12/preco", json=dado_repetido)


    #ASSERT

    assert resposta.status_code == 409

    assert resposta.json() == {"detail": "O novo preço não deve ser igual ao preço antigo."}

    conexao = conectar_banco_teste()

    preco_encontrado = conexao.execute("""
    SELECT preco
    FROM produtos
    WHERE id = ?
    """, (12,)).fetchone()

    assert preco_encontrado is not None

    assert preco_encontrado["preco"] == 890.50

    conexao.close()




def test_consultar_historico_precos_api(monkeypatch, tmp_path):

    caminho_banco = tmp_path / "teste_historico.db"

    def conectar_fake():
        ligacao = sqlite3.connect(caminho_banco)
        ligacao.row_factory = sqlite3.Row

        return ligacao

    conexao = conectar_fake()

    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    preco REAL NOT NULL
    )
    """)

    cursor.execute("""CREATE TABLE historico_precos (
    produto_Id INTEGER,
    preco_antigo REAL,
    novo_preco REAL,
    data_hora TEXT
    )
    """)


    cursor.execute(
        """INSERT INTO produtos (id, nome, preco) VALUES (?, ?, ?)
        """, (5, "Notebook", 2700.00)
    )


    cursor.execute(
        """INSERT INTO historico_precos (produto_id, preco_antigo, novo_preco, data_hora)
        VALUES (?, ?, ?, ?)""", (5, 2300.00, 2500.00, "2026-10-20 10:00:00")
    )


    cursor.execute(
        """INSERT INTO historico_precos (produto_id, preco_antigo, novo_preco, data_hora)
        VALUES (?, ?, ?, ?)""", (5, 2500.00, 2600.00, "2026-10-22 14:30:00")
    )

    cursor.execute(
        """INSERT INTO historico_precos (produto_id, preco_antigo, novo_preco, data_hora)
        VALUES (?, ?, ?, ?)""", (5, 2600.00, 2700.00, "2026-10-24 09:15:00")
    )


    conexao.commit()

    conexao.close()


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_fake
    )


    client = TestClient(app)

    response = client.get("/produtos/5/historico_precos")


    assert response.status_code == 200

    assert response.json()['produto_id'] == 5

    assert len(response.json()['historico']) == 3

    assert response.json()['historico'][0]['novo_preco'] == 2700.00

    assert response.json()['historico'][0]['data_hora'] == "2026-10-24 09:15:00"

    assert response.json()['historico'][1]['novo_preco'] == 2600.00

    assert response.json()['historico'][2]['novo_preco'] == 2500.00







def test_consultar_historico_precos_produto_inexistente(monkeypatch, tmp_path):


    caminho_banco = tmp_path / "teste_produto_inexistente.db"


    def conectar_fake():
        ligacao = sqlite3.connect(caminho_banco)
        ligacao.row_factory = sqlite3.Row

        return ligacao


    conexao = conectar_fake()

    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    preco REAL NOT NULL
    )
    """)


    conexao.commit()

    conexao.close()


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_fake
    )


    client = TestClient(app)


    response = client.get("/produtos/999/historico_precos")


    assert response.status_code == 404

    assert response.json()['detail'] == "Produto não encontrado."



def test_consultar_historico_precos_retorna_erro_no_banco_corretamente(monkeypatch):


    def conexao_invalida_teste():
        raise sqlite3.OperationalError("Falha simulada no banco.")


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conexao_invalida_teste
    )


    client = TestClient(app)

    response = client.get("/produtos/5/historico_precos")

    assert response.status_code == 500

    assert response.json()['detail'] == "Erro no banco."



def test_consultar_historico_precos_lista_vazia(monkeypatch, tmp_path):

    caminho_banco = tmp_path / "teste_historico_retorna_lista_vazia.db"

    def conectar_fake():
        ligacao = sqlite3.connect(caminho_banco)
        ligacao.row_factory = sqlite3.Row

        return ligacao


    conexao = conectar_fake()

    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    preco REAL NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE historico_precos (
    produto_id INTEGER,
    preco_antigo REAL,
    novo_preco REAL,
    data_hora TEXT
    )
    """)

    cursor.execute(
        """INSERT INTO produtos (id, nome, preco) VALUES (?, ?, ?)
        """,(10, "Mouse", 150.00)
    )

    conexao.commit()

    conexao.close()


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_fake
    )


    client = TestClient(app)

    response = client.get("/produtos/10/historico_precos")

    assert response.status_code == 200

    assert response.json()['produto_id'] == 10

    assert response.json()['historico'] == []




def test_consultar_historico_precos_id_invalido():

    client = TestClient(app)

    response = client.get("/produtos/0/historico_precos")

    assert response.status_code == 422



def test_consultar_historico_retorna_corretamente_o_erro_de_tipo_na_entrada_se_houver():

    client = TestClient(app)

    response = client.get("/produtos/abc/historico_precos")

    assert response.status_code == 422




def test_atualizar_produto_retorna_sucesso_corretamente_apos_operacao_bem_sucedida(tmp_path, monkeypatch):

    caminho_banco_teste = tmp_path / "teste_atualizar_produto_com_sucesso.db"


    def conectar_fake():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao


    conexao = conectar_fake()

    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE COLLATE NOCASE,
    preco REAL NOT NULL CHECK (preco > 0),
    estoque INTEGER NOT NULL CHECK (estoque >= 0)
    )
    """)


    cursor.execute("""CREATE TABLE historico_precos (
    produto_id INTEGER,
    preco_antigo REAL,
    novo_preco REAL,
    data_hora TEXT
    )
    """)


    cursor.execute("""INSERT INTO produtos (id, nome, preco, estoque) VALUES (?, ?, ?, ?)
    """, (5,"Mouse", 100.00, 10))


    conexao.commit()

    conexao.close()

    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_fake
    )


    def registrar_log_teste(mensagem):
        pass


    monkeypatch.setattr(
        produtos,
        "registrar_log",
        registrar_log_teste
    )




    resposta = client.patch("/produtos/5", json={"novo_estoque": 0})


    assert resposta is not None

    assert resposta.status_code == 200, resposta.text

    assert resposta.json()["novo_estoque"] == 0

    assert resposta.json()["novo_nome"] == "Mouse"

    assert resposta.json()["novo_preco"] == 100.00


    conexao_verificacao = conectar_fake()

    cursor_verificacao = conexao_verificacao.cursor()

    produto_salvo = cursor_verificacao.execute("""SELECT estoque
                                                  FROM produtos
                                                  WHERE id = ?
                                                  """, (5,)).fetchone()


    assert produto_salvo is not None

    assert produto_salvo['estoque'] == 0

    conexao_verificacao.close()




def test_substituir_produto_erro_banco(monkeypatch):

    def conectar_banco_com_erro():
        raise sqlite3.OperationalError("Falha simulada no banco.")


    monkeypatch.setattr(
        produtos,
  "conectar_banco",
        conectar_banco_com_erro
    )


    resposta = client.put("/produtos/11", json={"novo_nome": "Bis", "novo_preco": 100.00, "novo_estoque": 10})


    assert resposta.status_code == 500

    assert resposta.json()["detail"] == "Erro interno ao atualizar produto."





def test_patch_erro_banco(monkeypatch):

    def conexao_falha():
        raise sqlite3.OperationalError("Falha simulada no banco.")



    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conexao_falha
    )


    resposta = client.patch("/produtos/11", json={"novo_nome": "Bola", "novo_preco": 10, "novo_estoque": 0})


    assert resposta.status_code == 500


    assert resposta.json()["detail"] == "Erro no servidor."






def test_buscar_produto_erro_banco(monkeypatch):

    def conectar_banco_com_erro():
        raise sqlite3.OperationalError("Falha simulada no banco.")


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_com_erro
    )


    resposta = client.get("/produtos/11")


    assert resposta.status_code == 500

    assert resposta.json()['detail'] == "Erro interno no banco de dados."






def test_listar_produtos_banco_vazio(tmp_path, monkeypatch):

    caminho_banco_teste = tmp_path / "teste_listar_produtos_vazio.db"


    def conectar_banco_teste():
        ligacao = sqlite3.connect(caminho_banco_teste)
        ligacao.row_factory = sqlite3.Row

        return ligacao


    conexao = conectar_banco_teste()

    cursor = conexao.cursor()

    cursor.execute("""CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT,
    preco REAL,
    estoque INTEGER
    )
    """)

    conexao.commit()

    conexao.close()

    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_teste
    )


    resposta = client.get("/produtos")

    assert resposta.status_code == 200

    assert resposta.json() == []






def test_listar_produtos_erro_banco(monkeypatch):

    def conectar_banco_com_erro():
        raise sqlite3.OperationalError("Falha simulada no banco.")


    monkeypatch.setattr(
        produtos,
        "conectar_banco",
        conectar_banco_com_erro
    )


    resposta = client.get("/produtos")

    assert resposta.status_code == 500

    assert resposta.json()["detail"] == "Erro interno ao listar produtos."