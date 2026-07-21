"""Relatórios consolidados do sistema."""

import sqlite3

from banco import conectar_banco


def obter_relatorio_clientes_status() -> dict[str, int | float] | None:
    conexao = conectar_banco()

    try:
        resultado = conexao.execute(
            """
            SELECT
                COUNT(*) AS total_clientes,
                COALESCE(SUM(CASE WHEN ativo = 1 THEN 1 ELSE 0 END), 0)
                    AS total_ativos,
                COALESCE(SUM(CASE WHEN ativo = 0 THEN 1 ELSE 0 END), 0)
                    AS total_inativos
            FROM clientes
            """
        ).fetchone()

        total_clientes = resultado["total_clientes"]
        total_ativos = resultado["total_ativos"]
        total_inativos = resultado["total_inativos"]

        if total_clientes == 0:
            porcentagem_ativos = 0.0
            porcentagem_inativos = 0.0
        else:
            porcentagem_ativos = total_ativos / total_clientes * 100
            porcentagem_inativos = total_inativos / total_clientes * 100

        return {
            "total_clientes": total_clientes,
            "total_ativos": total_ativos,
            "total_inativos": total_inativos,
            "porcentagem_ativos": round(porcentagem_ativos, 2),
            "porcentagem_inativos": round(porcentagem_inativos, 2),
        }

    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        return None

    finally:
        conexao.close()


def obter_relatorio_produtos() -> dict[str, int | float] | None:
    conexao = conectar_banco()

    try:
        resultado = conexao.execute(
            """
            SELECT
                COUNT(*) AS total_produtos,
                COALESCE(SUM(estoque), 0) AS total_unidades,
                COALESCE(SUM(preco * estoque), 0) AS valor_estoque
            FROM produtos
            """
        ).fetchone()

        return {
            "total_produtos": resultado["total_produtos"],
            "total_unidades": resultado["total_unidades"],
            "valor_estoque": round(resultado["valor_estoque"], 2),
        }

    except sqlite3.Error as erro:
        print(f"Erro no banco de dados: {erro}")
        return None

    finally:
        conexao.close()


def exibir_relatorios() -> None:
    clientes = obter_relatorio_clientes_status()
    produtos = obter_relatorio_produtos()

    if clientes is None or produtos is None:
        print("Não foi possível gerar os relatórios.")
        return

    print("\n===== RELATÓRIO DE CLIENTES =====")
    print(f"Total de clientes: {clientes['total_clientes']}")
    print(
        f"Clientes ativos: {clientes['total_ativos']} - "
        f"{clientes['porcentagem_ativos']:.2f}%"
    )
    print(
        f"Clientes inativos: {clientes['total_inativos']} - "
        f"{clientes['porcentagem_inativos']:.2f}%"
    )

    print("\n===== RELATÓRIO DE PRODUTOS =====")
    print(f"Produtos cadastrados: {produtos['total_produtos']}")
    print(f"Unidades em estoque: {produtos['total_unidades']}")
    print(f"Valor estimado do estoque: R$ {produtos['valor_estoque']:.2f}")
