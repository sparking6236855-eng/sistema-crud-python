"""Validações e funções de entrada reutilizáveis."""

import re

PADRAO_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validar_email(email: str) -> bool:
    """Retorna True quando o e-mail possui um formato básico válido."""
    if not isinstance(email, str):
        return False
    return bool(PADRAO_EMAIL.fullmatch(email.strip()))


def pedir_inteiro(mensagem: str) -> int | None:
    try:
        return int(input(mensagem))
    except ValueError:
        print("Digite um número inteiro válido.")
        return None


def pedir_float(mensagem: str) -> float | None:
    try:
        valor = input(mensagem).strip().replace(",", ".")
        return float(valor)
    except ValueError:
        print("Digite um valor numérico válido.")
        return None


def confirmar_acao(mensagem: str) -> bool:
    resposta = input(mensagem).strip().lower()
    return resposta == "s"


def texto_status(status: int) -> str:
    return "ativo" if status == 1 else "inativo"
