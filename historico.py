"""Consultas do histórico de status dos clientes."""

import sqlite3

from banco import conectar_banco
from utils import texto_status, validar_email


def consultar_historico_status_cliente(email: str) -> list[sqlite3.Row]:
    email = email.strip().lower()

    if not validar_email(email):
        print("E-mail inválido.")
        return []

    conexao = conectar_banco()

    try:
        cliente = conexao.execute(
            """
            SELECT id, nome, email
            FROM clientes
            WHERE email = ?
            """,
            (email,),
        ).fetchone()

        if cliente is None:
            print("Cliente não encontrado.")
            return []

        cursor = conexao.execute(
            """
            SELECT
                status_anterior,
                status_novo,
                motivo,
                data_hora
            FROM historico_status_clientes
            WHERE cliente_id = ?
            ORDER BY data_hora DESC, id DESC
            """,
            (cliente["id"],),
        )
        return cursor.fetchall()

    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        return []

    finally:
        conexao.close()


def acao_consultar_historico_status() -> None:
    email = input("Digite o e-mail do cliente: ")
    historicos = consultar_historico_status_cliente(email)

    if not historicos:
        print("Nenhuma alteração de status encontrada.")
        return

    print("\n===== HISTÓRICO DE STATUS =====")
    for historico in historicos:
        print("------------------------------")
        print(f"Data e hora: {historico['data_hora']}")
        print(f"Status anterior: {texto_status(historico['status_anterior'])}")
        print(f"Status novo: {texto_status(historico['status_novo'])}")
        print(f"Motivo: {historico['motivo']}")
