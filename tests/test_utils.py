import pytest

from utils import texto_status, validar_email


@pytest.mark.parametrize(
    "email",
    [
        "teste@gmail.com",
        "usuario.nome@empresa.com.br",
        "a@b.com",
    ],
)
def test_validar_email_valido(email):
    assert validar_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        "",
        "testegmail.com",
        "teste@gmailcom",
        "teste @gmail.com",
        "@gmail.com",
        None,
    ],
)
def test_validar_email_invalido(email):
    assert validar_email(email) is False


def test_texto_status():
    assert texto_status(1) == "ativo"
    assert texto_status(0) == "inativo"
