import sqlite3
from datetime import datetime

from banco import conectar_banco
from logs.logs import registrar_log


def registrar_venda(
    cliente_id: int,
    produto_id: int,
    quantidade: int
):
    """
    Descrição: A função registrar_venda() é responsável por realizar uma venda válida,
    registrar na tabela vendas, obter o identificador único da venda,
    reduzir o estoque do produto quando houver sucesso.

    Parâmetros:
    cliente_id = Identificador único do comprador na venda.
    produto_id = identificador único do produto que será vendido.
    quantidade = quantidade de unidades do produto que serão compradas.

    OBS: Os identificadores devem ser números inteiros maiores que zero e não podem ser booleanos.
    A existência do cliente e do produto é validada posteriormente no banco de dados.
    A quantidade deve ser um número inteiro maior que zero e não pode ser booleana,
    pois não é válida uma venda com quantidade igual a zero ou negativa.

    Retorno:
    sucesso = Chave que indica se a operação foi bem-sucedida ou não.
    True = Venda bem-sucedida, operação concluída com sucesso.
    False = Operação não concluída.

    erro = mensagem resumida explicando o motivo da falha.

    """

    # Tupla usada para percorrer as três entradas nas validações
    valores = (cliente_id, produto_id, quantidade)

    # Impede que True e False sejam aceitos como números inteiros
    if any(isinstance(valor, bool) for valor in valores):
        return {
            "sucesso": False,
            "erro": (
                "Os identificadores e a quantidade "
                "devem ser números inteiros."
            )
        }

    # Verifica se todas as entradas são números inteiros
    if not all(isinstance(valor, int) for valor in valores):
        return {
            "sucesso": False,
            "erro": (
                "Os identificadores e a quantidade "
                "devem ser números inteiros."
            )
        }

    # Impede identificadores, quantidade zero e números negativos
    if any(valor <= 0 for valor in valores):
        return {
            "sucesso": False,
            "erro": (
                "Os identificadores e a quantidade "
                "devem ser maiores que zero."
            )
        }

    # Permite verificar no finally se a conexão foi criada
    conexao = None

    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        # Verifica se o cliente existe
        cursor.execute(
            """
            SELECT id
            FROM clientes
            WHERE id = ?
            """,
            (cliente_id,)
        )

        cliente = cursor.fetchone()

        if cliente is None:
            return {
                "sucesso": False,
                "erro": "Cliente não encontrado."
            }

        # Busca os dados necessários do produto
        cursor.execute(
            """
            SELECT preco, estoque, ativo
            FROM produtos
            WHERE id = ?
            """,
            (produto_id,)
        )

        produto = cursor.fetchone()

        if produto is None:
            return {
                "sucesso": False,
                "erro": "Produto não encontrado."
            }

        preco, estoque, ativo = produto

        if not ativo:
            return {
                "sucesso": False,
                "erro": "Produto inativo."
            }

        if preco <= 0:
            return {
                "sucesso": False,
                "erro": "O produto possui um preço inválido."
            }

        if quantidade > estoque:
            return {
                "sucesso": False,
                "erro": (
                    f"Estoque insuficiente. "
                    f"Disponível: {estoque}."
                )
            }

        valor_total = preco * quantidade

        data_hora = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        # Inicia a transação principal
        cursor.execute("BEGIN")

        # Registra a venda
        cursor.execute(
            """
            INSERT INTO vendas (
                cliente_id,
                produto_id,
                quantidade,
                valor_unitario,
                valor_total,
                data_hora
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                cliente_id,
                produto_id,
                quantidade,
                preco,
                valor_total,
                data_hora,
            )
        )

        venda_id = cursor.lastrowid

        # Atualiza o estoque e verifica novamente sua disponibilidade
        cursor.execute(
            """
            UPDATE produtos
            SET estoque = estoque - ?
            WHERE id = ?
              AND estoque >= ?
            """,
            (
                quantidade,
                produto_id,
                quantidade,
            )
        )

        if cursor.rowcount == 0:
            conexao.rollback()

            return {
                "sucesso": False,
                "erro": (
                    "Estoque insuficiente ou alterado "
                    "por outra venda."
                )
            }

        # Confirma a venda e a redução do estoque
        conexao.commit()

        # O log é auxiliar e ocorre somente depois do commit
        try:
            registrar_log(
                f"Venda {venda_id} registrada: "
                f"cliente={cliente_id}, "
                f"produto={produto_id}, "
                f"quantidade={quantidade}, "
                f"valor_total={valor_total:.2f}"
            )
        except OSError:
            print(
                "Aviso: a venda foi realizada com sucesso, "
                "mas houve uma falha ao gravar o log."
            )

        return {
            "sucesso": True,
            "venda_id": venda_id,
            "cliente_id": cliente_id,
            "produto_id": produto_id,
            "quantidade": quantidade,
            "valor_unitario": preco,
            "valor_total": valor_total,
            "data_hora": data_hora
        }

    except sqlite3.Error:
        if (
            conexao is not None
            and conexao.in_transaction
        ):
            conexao.rollback()

        return {
            "sucesso": False,
            "erro": (
                "Não foi possível registrar a venda "
                "devido a um erro no banco."
            )
        }

    finally:
        if conexao is not None:
            conexao.close()