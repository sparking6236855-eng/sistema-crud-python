"""Operações de produtos usando SQLite."""

import sqlite3
import psycopg
from sistema_crud.banco import conectar_banco, conectar_postgres
from sistema_crud.logs.logs import registrar_log
from sistema_crud.utils import confirmar_acao, pedir_float, pedir_inteiro
import math
from datetime import datetime
from decimal import Decimal

def listar_produtos_postgres() -> list[dict]:

    conexao = None

    try:

        conexao = conectar_postgres()

        cursor = conexao.cursor()

        cursor.execute("""SELECT id, nome, preco, estoque, ativo FROM produtos""")

        produtos_encontrados = cursor.fetchall()

        itens = [{"id": produto[0], "nome": produto[1], "preco": produto[2], "estoque": produto[3], "ativo": produto[4]}
                 for produto in produtos_encontrados]

        return itens

    finally:
        if conexao is not None:
            conexao.close()

def cadastrar_produto(nome, preco: float | int, estoque: int) -> dict:

    if not isinstance(nome, str):
        return {
            "sucesso": False,
            "erro": "O nome deve ser um texto."
        }


    nome = nome.strip().title()


    if not nome:
        print("Nome inválido.")
        return {
            "sucesso": False,
            "erro": "Nome inválido."
        }

    if len(nome) < 3:
        return {
            "sucesso": False,
            "erro": "O nome deve ter pelo menos 3 caracteres."
        }


    if isinstance(preco, bool) or not isinstance(preco, (int, float)):
        return {
            "sucesso": False,
            "erro": "O preço deve ser inteiro ou decimal."
        }


    preco = round(float(preco), 2)


    if preco <= 0:
        print("O preço deve ser maior que zero.")
        return {
            "sucesso": False,
            "erro": "O preço deve ser maior que zero."
        }


    if preco > 1_000_000:
        return {
            "sucesso": False,
            "erro": "O preço não pode ser maior que 1.000.000."
        }

    if isinstance(estoque, bool) or not isinstance(estoque, int):
        return {
            "sucesso": False,
            "erro": "O estoque deve ser um número inteiro."
        }


    if estoque < 0:
        print("O estoque não pode ser negativo.")
        return {
            "sucesso": False,
            "erro": "O estoque não pode ser negativo."
        }

    conexao = None

    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO produtos (nome, preco, estoque)
            VALUES (?, ?, ?)
            """,
            (nome, preco, estoque)
        )

        produto_id = cursor.lastrowid

        conexao.commit()
        registrar_log(f"Produto cadastrado: {nome}")
        print("Produto cadastrado com sucesso.")


        return {
            "sucesso": True,
            "produto_id": produto_id,
            "nome": nome,
            "preco": preco,
            "estoque": estoque
        }


    except sqlite3.IntegrityError:
        if conexao is not None and conexao.in_transaction:
            conexao.rollback()
        print("Erro: já existe um produto com esse nome.")
        return {
            "sucesso": False,
            "erro": "Já existe um produto com esse nome."
        }

    except sqlite3.Error as erro:
        if conexao is not None and conexao.in_transaction:
            conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return {
            "sucesso": False,
            "erro": "Não foi possível cadastrar o produto por erro no banco."
        }

    finally:
        if conexao is not None:
            conexao.close()


def listar_produtos(preco_maximo: float | None = None, nome: str | None = None,
                    limite: int = 10, offset: int = 0) -> list[dict]:

    conexao = None


    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()


        consulta =  """SELECT id, nome, preco, estoque
                       FROM produtos
                       """

        parametros = []

        condicoes = []

        if preco_maximo is not None:
            condicoes.append("preco <= ?")
            parametros.append(preco_maximo)


        if nome is not None:
            condicoes.append("nome LIKE ?")
            parametros.append(f"%{nome}%")


        filtros_sql = " AND ".join(condicoes)

        if condicoes:
            consulta += " WHERE " + filtros_sql

        consulta +=  " ORDER BY nome ASC "

        consulta += " LIMIT ? OFFSET ? "

        parametros.append(limite)
        parametros.append(offset)

        cursor.execute(consulta, tuple(parametros), )

        linhas = cursor.fetchall()

        return [dict(linha) for linha in linhas]



    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        raise

    finally:
        if conexao is not None:
            conexao.close()


def buscar_produto_por_id(produto_id: int) -> sqlite3.Row | None:
    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            SELECT id, nome, preco, estoque
            FROM produtos
            WHERE id = ?
            """,
            (produto_id,),
        )
        return cursor.fetchone()


    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        return None

    finally:
        conexao.close()


def buscar_produtos_por_nome(termo: str) -> list[sqlite3.Row]:
    termo = termo.strip()

    if not termo:
        print("Termo de busca inválido.")
        return []

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            SELECT id, nome, preco, estoque
            FROM produtos
            WHERE nome LIKE ? COLLATE NOCASE
            ORDER BY nome ASC
            """,
            (f"%{termo}%",),
        )
        return cursor.fetchall()

    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        return []

    finally:
        conexao.close()





def atualizar_produto(
    produto_id: int,
    novo_nome: str,
    novo_preco: float,
    novo_estoque: int,
) -> dict:

    if type(produto_id) is not int or produto_id <= 0:
        return {"sucesso": False, "erro": "ID inválido."}

    if not isinstance(novo_nome, str) or not novo_nome.strip():
        return {
            "sucesso": False,
            "erro": "O nome do produto não pode ficar vazio."
        }

    novo_nome = novo_nome.strip().title()

    try:
        if isinstance(novo_preco, bool):
            raise ValueError

        novo_preco = round(float(novo_preco), 2)

    except (TypeError, ValueError, OverflowError):
        return {"sucesso": False, "erro": "Preço inválido."}

    if not math.isfinite(novo_preco) or novo_preco <= 0:
        return {"sucesso": False, "erro": "Preço inválido."}

    if type(novo_estoque) is not int or novo_estoque < 0:
        return {"sucesso": False, "erro": "Estoque inválido."}

    conexao = None

    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        produto = cursor.execute(
            """
            SELECT preco
            FROM produtos
            WHERE id = ?
            """,
            (produto_id,)
        ).fetchone()

        if produto is None:
            return {
                "sucesso": False,
                "erro": "Produto não encontrado no sistema."
            }

        preco_antigo = produto[0]

        update = cursor.execute(
            """
            UPDATE produtos
            SET nome = ?, preco = ?, estoque = ?
            WHERE id = ?
            """,
            (novo_nome, novo_preco, novo_estoque, produto_id)
        )

        if update.rowcount == 0:
            conexao.rollback()
            return {
                "sucesso": False,
                "erro": "O produto não pôde ser atualizado."
            }

        if round(float(preco_antigo), 2) != novo_preco:
            data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute(
                """
                INSERT INTO historico_precos
                (produto_id, preco_antigo, novo_preco, data_hora)
                VALUES (?, ?, ?, ?)
                """,
                (produto_id, preco_antigo, novo_preco, data_hora)
            )

        conexao.commit()

    except sqlite3.IntegrityError:
        if conexao is not None:
            conexao.rollback()

        return {
            "sucesso": False,
            "erro": "Violação de integridade dos dados."
        }

    except sqlite3.Error as erro:
        if conexao is not None:
            conexao.rollback()

        print(f"Erro no banco de dados: {erro}")

        return {"sucesso": False, "erro": "Erro no banco."}

    finally:
        if conexao is not None:
            conexao.close()

    try:
        registrar_log(
            f"Produto atualizado: ID {produto_id} | "
            f"{novo_nome} | R$ {novo_preco:.2f} | "
            f"Estoque {novo_estoque}"
        )
    except Exception as erro:
        print(f"Produto atualizado, mas houve erro no log: {erro}")

    print("Produto atualizado com sucesso.")

    return {
        "sucesso": True,
        "produto_id": produto_id,
        "novo_nome": novo_nome,
        "novo_preco": novo_preco,
        "novo_estoque": novo_estoque
    }



def adicionar_estoque(produto_id: int, quantidade: int) -> bool:
    if produto_id <= 0 or quantidade <= 0:
        print("ID ou quantidade inválida.")
        return False

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            UPDATE produtos
            SET estoque = estoque + ?
            WHERE id = ?
            """,
            (quantidade, produto_id),
        )

        if cursor.rowcount == 0:
            conexao.rollback()
            print("Produto não encontrado.")
            return False

        conexao.commit()
        registrar_log(
            f"Estoque adicionado: produto ID {produto_id} | Quantidade {quantidade}"
        )
        print("Estoque adicionado com sucesso.")
        return True

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

    finally:
        conexao.close()


def subtrair_estoque(produto_id: int, quantidade: int) -> bool:
    if produto_id <= 0 or quantidade <= 0:
        print("ID ou quantidade inválida.")
        return False

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            UPDATE produtos
            SET estoque = estoque - ?
            WHERE id = ?
              AND estoque >= ?
            """,
            (quantidade, produto_id, quantidade),
        )

        if cursor.rowcount == 0:
            produto = conexao.execute(
                "SELECT estoque FROM produtos WHERE id = ?",
                (produto_id,),
            ).fetchone()
            conexao.rollback()

            if produto is None:
                print("Produto não encontrado.")
            else:
                print("Estoque insuficiente para essa retirada.")
            return False

        conexao.commit()
        registrar_log(
            f"Estoque subtraído: produto ID {produto_id} | Quantidade {quantidade}"
        )
        print("Estoque subtraído com sucesso.")
        return True

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

    finally:
        conexao.close()


def remover_produto(produto_id: int) -> dict:

    if isinstance(produto_id, bool) or not isinstance(produto_id, int):
        return {
            "sucesso": False,
            "erro": "O ID deve ser um número inteiro."
        }



    if produto_id <= 0:
        print("ID inválido.")
        return {
            "sucesso": False,
            "erro": "ID inválido."
        }

    conexao = conectar_banco()

    try:
        produto = conexao.execute(
            "SELECT nome FROM produtos WHERE id = ?",
            (produto_id,),
        ).fetchone()

        if produto is None:
            print("Produto não encontrado.")
            return {
                "sucesso": False,
                "erro": "Produto não encontrado."
            }

        conexao.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
        conexao.commit()
        registrar_log(f"Produto removido: ID {produto_id} - {produto['nome']}")
        print("Produto removido com sucesso.")
        return {
            "sucesso": True,
            "produto_id": produto_id
        }

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return {
            "sucesso": False,
            "erro": "O produto não pode ser removido por erro no banco."
        }

    finally:
        conexao.close()


def mostrar_produto(produto: sqlite3.Row) -> None:
    print(
        f"ID: {produto['id']} | Nome: {produto['nome']} | "
        f"Preço: R$ {produto['preco']:.2f} | Estoque: {produto['estoque']}"
    )


def acao_cadastrar_produto() -> None:
    nome = input("Digite o nome do produto: ")
    preco = pedir_float("Digite o preço: R$ ")
    if preco is None:
        return
    estoque = pedir_inteiro("Digite o estoque inicial: ")
    if estoque is None:
        return
    cadastrar_produto(nome, preco, estoque)


def acao_listar_produtos() -> None:
    produtos = listar_produtos()

    if not produtos:
        print("Nenhum produto cadastrado.")
        return

    print("\n===== PRODUTOS =====")
    for produto in produtos:
        mostrar_produto(produto)


def acao_buscar_produtos() -> None:
    termo = input("Digite o nome completo ou parcial: ")
    produtos = buscar_produtos_por_nome(termo)

    if not produtos:
        print("Nenhum produto encontrado.")
        return

    for produto in produtos:
        mostrar_produto(produto)


def acao_atualizar_produto() -> None:
    produto_id = pedir_inteiro("Digite o ID do produto: ")
    if produto_id is None:
        return
    novo_nome = input("Digite o novo nome: ")
    novo_preco = pedir_float("Digite o novo preço: R$ ")
    if novo_preco is None:
        return
    novo_estoque = pedir_inteiro("Digite o novo estoque: ")
    if novo_estoque is None:
        return
    atualizar_produto(produto_id, novo_nome, novo_preco, novo_estoque)


def acao_adicionar_estoque() -> None:
    produto_id = pedir_inteiro("Digite o ID do produto: ")
    quantidade = pedir_inteiro("Digite a quantidade para adicionar: ")
    if produto_id is None or quantidade is None:
        return
    adicionar_estoque(produto_id, quantidade)


def acao_subtrair_estoque() -> None:
    produto_id = pedir_inteiro("Digite o ID do produto: ")
    quantidade = pedir_inteiro("Digite a quantidade para subtrair: ")
    if produto_id is None or quantidade is None:
        return
    subtrair_estoque(produto_id, quantidade)


def acao_remover_produto() -> None:
    produto_id = pedir_inteiro("Digite o ID do produto: ")
    if produto_id is None:
        return

    if not confirmar_acao("Tem certeza que deseja remover o produto? (s/n): "):
        print("Remoção cancelada.")
        return

    remover_produto(produto_id)





def atualizar_preco_produto(produto_id: int, novo_preco: int | float):


    """

    The objective of the function is to update the price of an existing product in the database
    with a new valid price according to the business rules.

    produto_id: A unique identifier of an existing product in the database.

    novo_preco: A parameter containing the valid value used to update the price in the database.

    In case of success, the function returns a dictionary with: sucesso=True, produto_id,
    preco_antigo, novo_preco, and data_hora.

    In case of an error, the function returns a dictionary with: sucesso=False
    and a brief message explaining the reason for the error.




    O objetivo da função é atualizar o preço de um produto existente no banco de dados
    com um novo preço valido segundo as regras de negócio.

    Os parâmetros.

    -produto_id: Identificador único de um produto existente no banco de dados.
    -novo_preco: Parâmetro com o valor valido para atualizar o preço no banco de dados.

    A função retorna um dicionário com sucesso: True, produto_id, novo_preco, preco_antigo,
    data_hora.

    Ou a função retorna um dicionário com sucesso: False e uma mensagem resumida explicando
    o erro.
    """


    if isinstance(produto_id, bool) or not isinstance(produto_id, int):
        return{
            "sucesso": False,
            "erro": "O identificador do produto deve ser inteiro e não booleano."
        }


    if produto_id <= 0:
        return{"sucesso": False,
               "erro": "O identificador do produto deve ser inteiro e positivo."
        }


    if isinstance(novo_preco, bool) or not isinstance(novo_preco, int | float):
        return{"sucesso": False,
               "erro": "O novo preço deve ser inteiro ou decimal não booleano."
        }

    if isinstance(novo_preco, float) and not math.isfinite(novo_preco):
        return{"sucesso": False,
               "erro": "O novo preço deve ser um valor numérico finito."
        }


    novo_preco = round(novo_preco, 2)


    if novo_preco <= 0 or novo_preco > 1_000_000.00:
        return{"sucesso": False,
               "erro": "O novo preço deve ser maior que zero e menor ou igual a 1_000_000,00."
        }




    conexao = None


    try:

        conexao = conectar_banco()

        cursor = conexao.cursor()



        cursor.execute("""
        SELECT preco
        FROM produtos
        WHERE id = ?
        """, (produto_id,))


        produto = cursor.fetchone()


        if produto is None:
            return{"sucesso": False,
                   "erro": "Produto não encontrado."
            }


        preco_antigo = round(produto[0], 2)


        if novo_preco == preco_antigo:
            return{"sucesso": False,
                   "erro": "O novo preço não deve ser igual ao preço antigo."
            }


        data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")



        # UPDATE do produto e INSERT do histórico fazem parte
        # da mesma transação. O commit só acontece se ambos funcionarem.
        cursor.execute("BEGIN")


        cursor.execute("""
        UPDATE produtos
        SET preco = ?
        WHERE id = ?
        """, (novo_preco, produto_id))


        if cursor.rowcount != 1:
            conexao.rollback()
            return{"sucesso": False,
                   "erro": "O preço não pôde ser alterado."
            }


        cursor.execute(
            """INSERT INTO historico_precos (produto_id, preco_antigo, novo_preco, data_hora)
            VALUES (?, ?, ?, ?)""", (produto_id, preco_antigo, novo_preco, data_hora)
        )


        conexao.commit()

        try:
            registrar_log(
                f"Identificador do produto = {produto_id} | "
                f"Preço antigo = R${preco_antigo:.2f} | "
                f"Novo preço = R${novo_preco:.2f} | "
                f"Data e hora = {data_hora}"
            )

        except OSError:
            print("Falha ao registrar log.")


        return {"sucesso": True,
               "produto_id": produto_id,
               "novo_preco": novo_preco,
               "preco_antigo": preco_antigo,
               "data_hora": data_hora
        }


    except sqlite3.Error:
        if conexao is not None and conexao.in_transaction:
            conexao.rollback()
        return{"sucesso": False,
               "erro": "Não foi possível atualizar o preço por erro no banco."
        }


    finally:
        if conexao is not None:
            conexao.close()




def remover_produto_ativo(produto_id):

    if isinstance(produto_id, bool) or not isinstance(produto_id, int):
        return {
            "sucesso": False,
            "erro": "O identificador do produto deve ser um número inteiro."
        }


    if produto_id <= 0:
        return {
            "sucesso": False,
            "erro": "O identificador do produto deve ser um número inteiro e positivo."
        }

    conexao = None

    try:

        conexao = conectar_banco()

        conexao.row_factory = sqlite3.Row

        cursor_preparacao = conexao.cursor()


        cursor = cursor_preparacao.execute("""
        SELECT nome, ativo
        FROM produtos
        WHERE id = ?
        """, (produto_id,)).fetchone()

        if cursor is None:
            return {
                    "sucesso": False,
                    "erro": "O produto não foi encontrado."
            }

        if cursor['ativo'] == 0:
            return {
                    "sucesso": False,
                    "erro": "O produto já está inativo."
            }

        update = conexao.execute("""
        UPDATE produtos
        SET "ativo" = 0
        WHERE id = ?
        """, (produto_id,))

        if update.rowcount == 0:
            conexao.rollback()
            return {
                    "sucesso": False,
                    "erro": "O produto não pôde ser desativado por erro no banco."
            }


        conexao.commit()

        try:

            registrar_log(f"O produto: {cursor['nome']} com o identificador: {produto_id} foi desativado.")

        except OSError:
            print("Erro ao registrar o log.")


        return {
                "sucesso": True,
                "produto_id": produto_id,
                "nome": cursor['nome']
        }


    except sqlite3.Error:
        if conexao is not None and conexao.in_transaction:
            conexao.rollback()
        return {
                "sucesso": False,
                "erro": "Erro no banco."
        }



    finally:
        if conexao is not None:
            conexao.close()






def consultar_historico_de_precos_dos_produtos(produto_id):

    if isinstance(produto_id, bool) or not isinstance(produto_id, int):
        return {
            "sucesso": False,
            "erro": "O identificador do produto deve ser um número inteiro."
        }

    if produto_id <= 0:
        return {
            "sucesso": False,
            "erro": "O identificador do produto deve ser um número positivo."
        }




    conexao = None

    try:


        conexao = conectar_banco()
        conexao.row_factory = sqlite3.Row

        cursor = conexao.cursor()

        produto = cursor.execute("""
                 SELECT id
                 FROM produtos
                 WHERE id = ?
                 """, (produto_id,)).fetchone()


        if produto is None:
            return {
                    "sucesso": False,
                    "erro": "Produto não encontrado."
        }


        historico = cursor.execute("""
        SELECT produtos.nome,
                historico_precos.preco_antigo,
                historico_precos.novo_preco,
                historico_precos.data_hora
        FROM historico_precos
        JOIN produtos
        ON historico_precos.produto_id = produtos.id
        WHERE historico_precos.produto_id = ?
        ORDER BY historico_precos.data_hora DESC
        """, (produto_id,)).fetchall()


        if not historico:
            return {
                    "sucesso": True,
                    "produto_id": produto_id,
                    "historico": []
        }


        historico_convertido = []


        for linha in historico:
            historico_convertido.append(dict(linha))


        return {
                "sucesso": True,
                "produto_id": produto_id,
                "historico": historico_convertido
        }

    except sqlite3.Error:
        return {
            "sucesso": False,
            "erro": "Erro no banco."
        }


    finally:
        if conexao is not None:
            conexao.close()



def remover_produto_ativo_postgres(produto_id: int):

    if isinstance(produto_id, bool) or not isinstance(produto_id, int):
        return {
            "sucesso": False,
            "erro": "O identificador do produto deve ser um número inteiro."
        }

    if produto_id <= 0:
        return {
            "sucesso": False,
            "erro": "O identificador do produto deve ser um número inteiro e positivo."
        }

    conexao = None

    try:
        conexao = conectar_postgres()
        cursor = conexao.cursor()

        cursor.execute("""SELECT nome, ativo
                          FROM produtos
                          WHERE id = %s
                          """, (produto_id,))

        produto_encontrado = cursor.fetchone()

        if produto_encontrado is None:
            return {
                "sucesso": False,
                "erro": "O produto não foi encontrado."
            }

        if produto_encontrado[1] is False:
            return {
                "sucesso": False,
                "erro": "O produto já está inativo."
            }

        cursor.execute("""UPDATE produtos
                          SET ativo = FALSE
                          WHERE id = %s AND ativo = TRUE
                          """, (produto_id,))

        if cursor.rowcount == 0:
            cursor.execute("""SELECT ativo
                              FROM produtos
                              WHERE id = %s
                              """, (produto_id,))

            estado_atual = cursor.fetchone()

            if estado_atual is None:
                conexao.rollback()
                return {
                    "sucesso": False,
                    "erro": "O produto não foi encontrado."
                }

            if estado_atual[0] is False:
                conexao.rollback()
                return {
                        "sucesso": False,
                        "erro": "O produto já está inativo."
                }

            conexao.rollback()
            return {
                "sucesso": False,
                "erro": "O produto não pôde ser desativado por erro no banco."
            }

        conexao.commit()

        return {
            "sucesso": True,
            "produto_id": produto_id,
            "nome": produto_encontrado[0]
        }

    except psycopg.Error:
        if conexao is not None:
            conexao.rollback()
        return {
            "sucesso": False,
            "erro": "Erro no banco."
        }

    finally:
        if conexao is not None:
            conexao.close()



def criar_produto_postgres(nome: str, preco: float | int | Decimal, estoque: int):

    if not isinstance(nome, str):
        return {
            "sucesso": False,
            "erro": "O nome do produto deve ser uma string."
        }

    if not nome.strip():
        return {
            "sucesso": False,
            "erro": "O nome do produto não pode estar vazio."
        }

    if not isinstance(preco, (int, Decimal, float)):
        return {
            "sucesso": False,
            "erro": "O preço do produto deve ser um número."
        }

    if isinstance(preco, bool):
        return {
            "sucesso": False,
            "erro": "O preço do produto não pode ser um valor booleano."
        }

    if preco <= 0:
        return {
            "sucesso": False,
            "erro": "O preço do produto deve ser maior que zero."
        }

    if not isinstance(estoque, int):
        return {
            "sucesso": False,
            "erro": "O estoque do produto deve ser um número inteiro."
        }

    if isinstance(estoque, bool):
        return {
            "sucesso": False,
            "erro": "O estoque do produto não pode ser um valor booleano."
        }

    if estoque < 0:
        return {
            "sucesso": False,
            "erro": "O estoque do produto não pode ser negativo."
        }

    conexao = None

    try:
        conexao = conectar_postgres()
        cursor = conexao.cursor()

        cursor.execute("""INSERT INTO produtos (nome, preco, estoque)
                       VALUES (%s, %s, %s)""", (nome, preco, estoque))

        conexao.commit()

        return {
            "sucesso": True,
            "mensagem": "Produto cadastrado com sucesso."
        }

    except psycopg.Error:
        if conexao is not None:
            conexao.rollback()
        return {
            "sucesso": False,
            "erro": "Erro ao cadastrar produto no banco de dados."
        }

    finally:
        if conexao is not None:
            conexao.close()




def menu_de_produtos():
    while True:
        print("\n===== MENU DE PRODUTOS =====")
        print(
            "1 - Cadastrar produto\n"
            "2 - Listar produtos\n"
            "3 - Buscar produto\n"
            "4 - Atualizar produto\n"
            "5 - Adicionar estoque\n"
            "6 - Subtrair estoque\n"
            "7 - Remover produto\n"
            "8 - Voltar"
        )

        opcao = pedir_inteiro("Escolha uma opção: ")

        acoes = {
            1: acao_cadastrar_produto,
            2: acao_listar_produtos,
            3: acao_buscar_produtos,
            4: acao_atualizar_produto,
            5: acao_adicionar_estoque,
            6: acao_subtrair_estoque,
            7: acao_remover_produto,
        }

        if opcao == 8:
            print("Voltando ao menu principal...")
            return

        acao = acoes.get(opcao)
        if acao is None:
            print("Opção inválida.")
            continue

        acao()
