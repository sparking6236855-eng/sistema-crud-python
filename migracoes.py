"""Ferramentas para migrar os antigos arquivos JSON para o SQLite."""

import json
from pathlib import Path
import sqlite3

from banco import BASE_DIR, conectar_banco, criar_banco
from utils import validar_email

PASTA_LEGADO = BASE_DIR / "data" / "legado"
ARQUIVO_CLIENTES = PASTA_LEGADO / "clientes_novos.json"
ARQUIVO_PRODUTOS = PASTA_LEGADO / "produtos_novos.json"


def carregar_json(caminho: Path) -> list[dict]:
    try:
        with caminho.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except FileNotFoundError:
        print(f"Arquivo não encontrado: {caminho}")
        return []
    except json.JSONDecodeError as erro:
        print(f"JSON inválido em {caminho.name}: {erro}")
        return []

    if not isinstance(dados, list):
        print(f"Formato inválido em {caminho.name}: era esperada uma lista.")
        return []

    return dados


def migrar_json_para_sqlite(
    arquivo_clientes: Path = ARQUIVO_CLIENTES,
    arquivo_produtos: Path = ARQUIVO_PRODUTOS,
) -> dict[str, int]:
    """Importa registros válidos sem duplicar e-mails ou nomes de produtos."""
    criar_banco()
    clientes = carregar_json(arquivo_clientes)
    produtos = carregar_json(arquivo_produtos)
    conexao = conectar_banco()
    clientes_importados = 0
    produtos_importados = 0

    try:
        for cliente in clientes:
            nome = str(cliente.get("nome", "")).strip().title()
            email = str(cliente.get("email", "")).strip().lower()

            try:
                idade = int(cliente.get("idade"))
            except (TypeError, ValueError):
                continue

            if not nome or idade < 0 or not validar_email(email):
                continue

            cursor = conexao.execute(
                """
                INSERT OR IGNORE INTO clientes (nome, idade, email)
                VALUES (?, ?, ?)
                """,
                (nome, idade, email),
            )
            clientes_importados += cursor.rowcount

        for produto in produtos:
            nome = str(produto.get("nome", "")).strip().title()

            try:
                preco = round(float(produto.get("preco")), 2)
                estoque = int(produto.get("estoque"))
            except (TypeError, ValueError):
                continue

            if not nome or preco <= 0 or estoque < 0:
                continue

            cursor = conexao.execute(
                """
                INSERT OR IGNORE INTO produtos (nome, preco, estoque)
                VALUES (?, ?, ?)
                """,
                (nome, preco, estoque),
            )
            produtos_importados += cursor.rowcount

        conexao.commit()

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro durante a migração: {erro}")
        return {"clientes_importados": 0, "produtos_importados": 0}

    finally:
        conexao.close()

    resultado = {
        "clientes_importados": clientes_importados,
        "produtos_importados": produtos_importados,
    }
    print(
        "Migração concluída: "
        f"{clientes_importados} cliente(s) e "
        f"{produtos_importados} produto(s) importado(s)."
    )
    return resultado


if __name__ == "__main__":
    migrar_json_para_sqlite()
