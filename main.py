"""Ponto de entrada do sistema CRUD."""

from banco import criar_banco
from clientes import menu_de_clientes
from logs.logs import mostrar_logs
from produtos import menu_de_produtos
from relatorios import exibir_relatorios
from utils import pedir_inteiro


def menu_principal() -> None:
    if not criar_banco():
        print("O sistema não pôde iniciar porque o banco não foi preparado.")
        return

    while True:
        print("\n===== MENU PRINCIPAL =====")
        print(
            "1 - Clientes\n"
            "2 - Produtos\n"
            "3 - Relatórios\n"
            "4 - Ver logs\n"
            "5 - Sair"
        )

        opcao = pedir_inteiro("Escolha uma opção: ")

        acoes = {
            1: menu_de_clientes,
            2: menu_de_produtos,
            3: exibir_relatorios,
            4: mostrar_logs,
        }

        if opcao == 5:
            print("Saindo do sistema...")
            return

        acao = acoes.get(opcao)
        if acao is None:
            print("Opção inválida.")
            continue

        acao()


if __name__ == "__main__":
    try:
        menu_principal()
    except KeyboardInterrupt:
        print("\nSistema encerrado pelo usuário.")
