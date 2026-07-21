from clientes import (
    alterar_email_cliente,
    alterar_idade_cliente,
    alterar_status_cliente,
    buscar_cliente_por_email,
    buscar_clientes_por_nome,
    cadastrar_cliente,
    listar_clientes,
    remover_cliente,
)
from historico import consultar_historico_status_cliente


def test_cadastrar_e_buscar_cliente():
    assert cadastrar_cliente("ana silva", 30, "ANA@GMAIL.COM") is True

    cliente = buscar_cliente_por_email("ana@gmail.com")

    assert cliente is not None
    assert cliente["nome"] == "Ana Silva"
    assert cliente["idade"] == 30
    assert cliente["ativo"] == 1


def test_bloquear_email_duplicado():
    assert cadastrar_cliente("Ana", 30, "ana@gmail.com") is True
    assert cadastrar_cliente("Outra Ana", 25, "ana@gmail.com") is False
    assert len(listar_clientes()) == 1


def test_buscar_cliente_por_nome_parcial():
    cadastrar_cliente("Ana Paula", 30, "ana@gmail.com")
    cadastrar_cliente("João", 22, "joao@gmail.com")

    encontrados = buscar_clientes_por_nome("ana")

    assert len(encontrados) == 1
    assert encontrados[0]["nome"] == "Ana Paula"


def test_alterar_idade_e_email():
    cadastrar_cliente("Ana", 30, "ana@gmail.com")

    assert alterar_idade_cliente("ana@gmail.com", 31) is True
    assert alterar_email_cliente("ana@gmail.com", "ana.nova@gmail.com") is True

    cliente = buscar_cliente_por_email("ana.nova@gmail.com")
    assert cliente["idade"] == 31


def test_simulacao_nao_altera_status():
    cadastrar_cliente("Ana", 30, "ana@gmail.com")

    assert alterar_status_cliente(
        "ana@gmail.com", 0, "Teste de simulação", simular=True
    ) is True

    cliente = buscar_cliente_por_email("ana@gmail.com")
    assert cliente["ativo"] == 1
    assert consultar_historico_status_cliente("ana@gmail.com") == []


def test_alterar_status_e_registrar_historico():
    cadastrar_cliente("Ana", 30, "ana@gmail.com")

    assert alterar_status_cliente(
        "ana@gmail.com", 0, "Solicitação do cliente", simular=False
    ) is True

    cliente = buscar_cliente_por_email("ana@gmail.com")
    historico = consultar_historico_status_cliente("ana@gmail.com")

    assert cliente["ativo"] == 0
    assert len(historico) == 1
    assert historico[0]["status_anterior"] == 1
    assert historico[0]["status_novo"] == 0


def test_remover_cliente():
    cadastrar_cliente("Ana", 30, "ana@gmail.com")

    assert remover_cliente("ana@gmail.com") is True
    assert buscar_cliente_por_email("ana@gmail.com") is None
