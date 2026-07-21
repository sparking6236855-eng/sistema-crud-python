"""Operações de clientes usando SQLite."""

from datetime import datetime
import sqlite3

from banco import conectar_banco
from logs.logs import registrar_log
from utils import confirmar_acao, pedir_inteiro, texto_status, validar_email


def cadastrar_cliente(nome: str, idade: int, email: str) -> bool:
    nome = nome.strip().title()
    email = email.strip().lower()

    if not nome:
        print("Nome inválido.")
        return False

    if idade < 0:
        print("Idade inválida.")
        return False

    if not validar_email(email):
        print("E-mail inválido.")
        return False

    conexao = conectar_banco()

    try:
        conexao.execute(
            """
            INSERT INTO clientes (nome, idade, email)
            VALUES (?, ?, ?)
            """,
            (nome, idade, email),
        )
        conexao.commit()
        registrar_log(f"Cliente cadastrado: {nome} - {email}")
        print("Cliente cadastrado com sucesso.")
        return True

    except sqlite3.IntegrityError:
        conexao.rollback()
        print("Erro: este e-mail já está cadastrado.")
        return False

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

    finally:
        conexao.close()


def listar_clientes(status: int | None = None) -> list[sqlite3.Row]:
    conexao = conectar_banco()

    try:
        if status is None:
            cursor = conexao.execute(
                """
                SELECT id, nome, idade, email, ativo
                FROM clientes
                ORDER BY nome ASC
                """
            )
        else:
            cursor = conexao.execute(
                """
                SELECT id, nome, idade, email, ativo
                FROM clientes
                WHERE ativo = ?
                ORDER BY nome ASC
                """,
                (status,),
            )

        return cursor.fetchall()

    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        return []

    finally:
        conexao.close()


def buscar_cliente_por_email(email: str) -> sqlite3.Row | None:
    email = email.strip().lower()

    if not validar_email(email):
        print("E-mail inválido.")
        return None

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            SELECT id, nome, idade, email, ativo
            FROM clientes
            WHERE email = ?
            """,
            (email,),
        )
        return cursor.fetchone()

    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        return None

    finally:
        conexao.close()


def buscar_clientes_por_nome(termo: str, status: int | None = None) -> list[sqlite3.Row]:
    termo = termo.strip()

    if not termo:
        print("Termo de busca inválido.")
        return []

    conexao = conectar_banco()
    termo_busca = f"%{termo}%"

    try:
        if status is None:
            cursor = conexao.execute(
                """
                SELECT id, nome, idade, email, ativo
                FROM clientes
                WHERE nome LIKE ? COLLATE NOCASE
                ORDER BY nome ASC
                """,
                (termo_busca,),
            )
        else:
            cursor = conexao.execute(
                """
                SELECT id, nome, idade, email, ativo
                FROM clientes
                WHERE nome LIKE ? COLLATE NOCASE
                  AND ativo = ?
                ORDER BY nome ASC
                """,
                (termo_busca, status),
            )

        return cursor.fetchall()

    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        return []

    finally:
        conexao.close()


def alterar_idade_cliente(email: str, nova_idade: int) -> bool:
    email = email.strip().lower()

    if not validar_email(email):
        print("E-mail inválido.")
        return False

    if nova_idade < 0:
        print("Idade inválida.")
        return False

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            UPDATE clientes
            SET idade = ?
            WHERE email = ?
            """,
            (nova_idade, email),
        )

        if cursor.rowcount == 0:
            conexao.rollback()
            print("Cliente não encontrado.")
            return False

        conexao.commit()
        registrar_log(f"Idade alterada: {email} -> {nova_idade}")
        print("Idade alterada com sucesso.")
        return True

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

    finally:
        conexao.close()


def alterar_email_cliente(email_atual: str, novo_email: str) -> bool:
    email_atual = email_atual.strip().lower()
    novo_email = novo_email.strip().lower()

    if not validar_email(email_atual) or not validar_email(novo_email):
        print("E-mail inválido.")
        return False

    if novo_email == email_atual:
        print("O novo e-mail deve ser diferente do e-mail atual.")
        return False

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            UPDATE clientes
            SET email = ?
            WHERE email = ?
            """,
            (novo_email, email_atual),
        )

        if cursor.rowcount == 0:
            conexao.rollback()
            print("Cliente não encontrado.")
            return False

        conexao.commit()
        registrar_log(f"E-mail alterado: {email_atual} -> {novo_email}")
        print("E-mail alterado com sucesso.")
        return True

    except sqlite3.IntegrityError:
        conexao.rollback()
        print("Erro: o novo e-mail já está cadastrado.")
        return False

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

    finally:
        conexao.close()


def alterar_status_cliente(
    email: str,
    novo_status: int,
    motivo: str,
    simular: bool = True,
) -> bool:
    email = email.strip().lower()
    motivo = motivo.strip()

    if not validar_email(email):
        print("E-mail inválido.")
        return False

    if novo_status not in (0, 1):
        print("Status inválido. Digite 0 para inativo ou 1 para ativo.")
        return False

    if not motivo or len(motivo) > 200:
        print("O motivo deve possuir entre 1 e 200 caracteres.")
        return False

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            """
            SELECT id, nome, email, ativo
            FROM clientes
            WHERE email = ?
            """,
            (email,),
        )
        cliente = cursor.fetchone()

        if cliente is None:
            print("Cliente não encontrado.")
            return False

        status_anterior = cliente["ativo"]

        if status_anterior == novo_status:
            print(f"O cliente já está {texto_status(novo_status)}.")
            return False

        acao = "reativar" if novo_status == 1 else "desativar"

        if simular:
            print(
                "SIMULAÇÃO: "
                f"{acao} {cliente['nome']} - {cliente['email']} | Motivo: {motivo}"
            )
            return True

        conexao.execute(
            """
            UPDATE clientes
            SET ativo = ?
            WHERE id = ?
            """,
            (novo_status, cliente["id"]),
        )

        data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conexao.execute(
            """
            INSERT INTO historico_status_clientes (
                cliente_id,
                status_anterior,
                status_novo,
                motivo,
                data_hora
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (cliente["id"], status_anterior, novo_status, motivo, data_hora),
        )

        conexao.commit()
        registrar_log(
            f"Status alterado: {cliente['email']} | "
            f"{texto_status(status_anterior)} -> {texto_status(novo_status)} | "
            f"Motivo: {motivo}"
        )
        print(f"Cliente {texto_status(novo_status)} com sucesso.")
        return True

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

    finally:
        conexao.close()


def remover_cliente(email: str) -> bool:
    email = email.strip().lower()

    if not validar_email(email):
        print("E-mail inválido.")
        return False

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            "SELECT nome FROM clientes WHERE email = ?",
            (email,),
        )
        cliente = cursor.fetchone()

        if cliente is None:
            print("Cliente não encontrado.")
            return False

        conexao.execute("DELETE FROM clientes WHERE email = ?", (email,))
        conexao.commit()
        registrar_log(f"Cliente removido: {cliente['nome']} - {email}")
        print("Cliente removido com sucesso.")
        return True

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return False

    finally:
        conexao.close()


def mostrar_cliente(cliente: sqlite3.Row) -> None:
    print(
        f"ID: {cliente['id']} | Nome: {cliente['nome']} | "
        f"Idade: {cliente['idade']} | E-mail: {cliente['email']} | "
        f"Status: {texto_status(cliente['ativo'])}"
    )


def acao_cadastrar_cliente() -> None:
    nome = input("Digite o nome: ")
    idade = pedir_inteiro("Digite a idade: ")
    if idade is None:
        return
    email = input("Digite o e-mail: ")
    cadastrar_cliente(nome, idade, email)


def acao_listar_clientes() -> None:
    clientes = listar_clientes()

    if not clientes:
        print("Nenhum cliente cadastrado.")
        return

    print("\n===== CLIENTES =====")
    for cliente in clientes:
        mostrar_cliente(cliente)


def acao_buscar_cliente_por_email() -> None:
    email = input("Digite o e-mail: ")
    cliente = buscar_cliente_por_email(email)

    if cliente is None:
        print("Cliente não encontrado.")
        return

    mostrar_cliente(cliente)


def acao_buscar_clientes_por_nome() -> None:
    termo = input("Digite o nome completo ou parcial: ")
    clientes = buscar_clientes_por_nome(termo)

    if not clientes:
        print("Nenhum cliente encontrado.")
        return

    for cliente in clientes:
        mostrar_cliente(cliente)


def acao_alterar_idade() -> None:
    email = input("Digite o e-mail do cliente: ")
    nova_idade = pedir_inteiro("Digite a nova idade: ")
    if nova_idade is None:
        return
    alterar_idade_cliente(email, nova_idade)


def acao_alterar_email() -> None:
    email_atual = input("Digite o e-mail atual: ")
    novo_email = input("Digite o novo e-mail: ")
    alterar_email_cliente(email_atual, novo_email)


def acao_alterar_status() -> None:
    email = input("Digite o e-mail do cliente: ")
    novo_status = pedir_inteiro("Digite 0 para inativo ou 1 para ativo: ")
    if novo_status is None:
        return
    motivo = input("Digite o motivo da alteração: ")
    simular = confirmar_acao("Deseja apenas simular a alteração? (s/n): ")
    alterar_status_cliente(email, novo_status, motivo, simular=simular)


def acao_listar_por_status() -> None:
    status = pedir_inteiro("Digite 0 para inativos ou 1 para ativos: ")
    if status not in (0, 1):
        print("Status inválido.")
        return

    clientes = listar_clientes(status)

    if not clientes:
        print(f"Nenhum cliente {texto_status(status)} encontrado.")
        return

    for cliente in clientes:
        mostrar_cliente(cliente)


def acao_remover_cliente() -> None:
    email = input("Digite o e-mail do cliente: ")

    if not confirmar_acao("Tem certeza que deseja remover o cliente? (s/n): "):
        print("Remoção cancelada.")
        return

    remover_cliente(email)


def menu_de_clientes() -> None:
    from historico import acao_consultar_historico_status

    while True:
        print("\n===== MENU DE CLIENTES =====")
        print(
            "1 - Cadastrar cliente\n"
            "2 - Listar clientes\n"
            "3 - Buscar por e-mail\n"
            "4 - Buscar por nome\n"
            "5 - Alterar idade\n"
            "6 - Alterar e-mail\n"
            "7 - Alterar status\n"
            "8 - Consultar histórico de status\n"
            "9 - Listar por status\n"
            "10 - Remover cliente\n"
            "11 - Voltar"
        )

        opcao = pedir_inteiro("Escolha uma opção: ")

        acoes = {
            1: acao_cadastrar_cliente,
            2: acao_listar_clientes,
            3: acao_buscar_cliente_por_email,
            4: acao_buscar_clientes_por_nome,
            5: acao_alterar_idade,
            6: acao_alterar_email,
            7: acao_alterar_status,
            8: acao_consultar_historico_status,
            9: acao_listar_por_status,
            10: acao_remover_cliente,
        }

        if opcao == 11:
            print("Voltando ao menu principal...")
            return

        acao = acoes.get(opcao)
        if acao is None:
            print("Opção inválida.")
            continue

        acao()
