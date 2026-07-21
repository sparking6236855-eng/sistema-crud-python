"""Operações de produtos usando SQLite."""

import sqlite3

from banco import conectar_banco
from logs.logs import registrar_log
from utils import confirmar_acao, pedir_float, pedir_inteiro


def cadastrar_produto(nome: str, preco: float, estoque: int) -> bool:
    nome = nome.strip().title()
    preco = round(float(preco), 2)

    if not nome:
        print("Nome inválido.")
        return False

    if preco <= 0:
        print("O preço deve ser maior que zero.")
        return False

    if estoque < 0:
        print("O estoque não pode ser negativo.")
        return False

    conexao = conectar_banco()

    try:
        conexao.execute(
            """
            INSERT INTO produtos (nome, preco, estoque)
            VALUES (?, ?, ?)
            """,
            (nome, preco, estoque),
        )
        conexao.commit()
        registrar_log(f"Produto cadastrado: {nome}")
        print("Produto cadastrado com sucesso.")
        return True

    except sqlite3.IntegrityError:
        conexao.rollback()
        print("Erro: já existe um produto com esse nome.")
        return False

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

    finally:
        conexao.close()


def listar_produtos() -> list[sqlite3.Row]:
    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            SELECT id, nome, preco, estoque
            FROM produtos
            ORDER BY nome ASC
            """
        )
        return cursor.fetchall()

    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        return []

    finally:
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
) -> bool:
    novo_nome = novo_nome.strip().title()
    novo_preco = round(float(novo_preco), 2)

    if produto_id <= 0:
        print("ID inválido.")
        return False

    if not novo_nome:
        print("O nome do produto não pode ficar vazio.")
        return False

    if novo_preco <= 0 or novo_estoque < 0:
        print("Preço ou estoque inválido.")
        return False

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            UPDATE produtos
            SET nome = ?, preco = ?, estoque = ?
            WHERE id = ?
            """,
            (novo_nome, novo_preco, novo_estoque, produto_id),
        )

        if cursor.rowcount == 0:
            conexao.rollback()
            print("Produto não encontrado.")
            return False

        conexao.commit()
        registrar_log(
            f"Produto atualizado: ID {produto_id} | "
            f"{novo_nome} | R$ {novo_preco:.2f} | Estoque {novo_estoque}"
        )
        print("Produto atualizado com sucesso.")
        return True

    except sqlite3.IntegrityError:
        conexao.rollback()
        print("Erro: já existe outro produto com esse nome.")
        return False

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

    finally:
        conexao.close()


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


def remover_produto(produto_id: int) -> bool:
    if produto_id <= 0:
        print("ID inválido.")
        return False

    conexao = conectar_banco()

    try:
        produto = conexao.execute(
            "SELECT nome FROM produtos WHERE id = ?",
            (produto_id,),
        ).fetchone()

        if produto is None:
            print("Produto não encontrado.")
            return False

        conexao.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
        conexao.commit()
        registrar_log(f"Produto removido: ID {produto_id} - {produto['nome']}")
        print("Produto removido com sucesso.")
        return True

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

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


def menu_de_produtos() -> None:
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
