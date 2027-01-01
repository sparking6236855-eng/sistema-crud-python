"""Configuração e inicialização do banco SQLite."""
from pathlib import Path
import os, psycopg
from dotenv import load_dotenv
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent
CAMINHO_BANCO = BASE_DIR / "sistema.db"


def conectar_banco(caminho_banco: str | Path | None = None) -> sqlite3.Connection:
    """Abre uma conexão SQLite configurada para o projeto."""
    caminho = Path(caminho_banco) if caminho_banco else CAMINHO_BANCO
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_banco(caminho_banco: str | Path | None = None) -> bool:
    """Cria as tabelas necessárias caso ainda não existam."""
    conexao = conectar_banco(caminho_banco)

    try:
        conexao.executescript(
            """
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                idade INTEGER NOT NULL CHECK (idade >= 0),
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                ativo INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE COLLATE NOCASE,
                preco REAL NOT NULL CHECK (preco > 0),
                estoque INTEGER NOT NULL DEFAULT 0 CHECK (estoque >= 0),
                ativo INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS historico_precos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                produto_id INTEGER NOT NULL,
                preco_antigo REAL NOT NULL CHECK (preco_antigo > 0),
                novo_preco REAL NOT NULL CHECK (novo_preco > 0),
                data_hora TEXT NOT NULL,
                FOREIGN KEY (produto_id)
                REFERENCES produtos(id)
            );

            CREATE TABLE IF NOT EXISTS historico_status_clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                status_anterior INTEGER NOT NULL CHECK (status_anterior IN (0, 1)),
                status_novo INTEGER NOT NULL CHECK (status_novo IN (0, 1)),
                motivo TEXT NOT NULL CHECK (LENGTH(motivo) BETWEEN 1 AND 200),
                data_hora TEXT NOT NULL,
                FOREIGN KEY (cliente_id)
                    REFERENCES clientes(id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_clientes_nome
                ON clientes(nome);

            CREATE INDEX IF NOT EXISTS idx_historico_cliente_data
                ON historico_status_clientes(cliente_id, data_hora DESC);
            """
        )
        colunas_clientes = {
            linha["name"]
            for linha in conexao.execute("PRAGMA table_info(clientes)").fetchall()
        }
        if "ativo" not in colunas_clientes:
            conexao.execute(
                "ALTER TABLE clientes "
                "ADD COLUMN ativo INTEGER NOT NULL DEFAULT 1"
            )

        colunas_produtos = {
            linha["name"]
            for linha in conexao.execute(
                "PRAGMA table_info(produtos)"
            ).fetchall()
        }

        if "ativo" not in colunas_produtos:
            conexao.execute(
                """
                ALTER TABLE produtos
                ADD COLUMN ativo INTEGER NOT NULL DEFAULT 1
                CHECK (ativo IN (0, 1))
                """
            )

        conexao.commit()
        return True

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro ao criar o banco de dados: {erro}")
        return False

    finally:
        conexao.close()






def conectar_postgres():

    load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

    host = os.getenv("PGHOST")

    porta = os.getenv("PGPORT")

    banco = os.getenv("PGDATABASE")

    usuario = os.getenv("PGUSER")

    senha = os.getenv("PGPASSWORD")

    conexao = psycopg.connect(host=host, port=porta, dbname=banco, user=usuario, password=senha)

    return conexao


def criar_tabela_produtos_postgres():

    conexao = None

    try:
        conexao = conectar_postgres()
        cursor = conexao.cursor()

        cursor.execute("""CREATE TABLE IF NOT EXISTS produtos(
        id SERIAL PRIMARY KEY,
        nome VARCHAR(50) NOT NULL CHECK (TRIM(nome) <> ''),
        preco NUMERIC(10, 2) NOT NULL CHECK (preco > 0),
        estoque INTEGER NOT NULL DEFAULT 0 CHECK (estoque >= 0)
        )
        """)

        conexao.commit()

    except psycopg.Error:
        if conexao is not None:
            conexao.rollback()
        raise

    finally:
        if conexao is not None:
            conexao.close()