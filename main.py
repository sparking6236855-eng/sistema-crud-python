#Exercício 5
from clientes import menu_de_clientes
from produtos import menu_de_produtos




def menu_principal():
    while True:
        print("\n=====MENU PRINCIPAL=====")
        print("1 - Clientes"
              "\n2 - Produtos"
              "\n3 - Sair")


        try:
            opcao = int(input("Escolha uma das opções do menu: "))

        except ValueError:
            print("Digite uma opção válida do menu")
            continue




        if opcao == 1:
            menu_de_clientes()


        elif opcao == 2:
            menu_de_produtos()


        elif opcao == 3:
            print("Saindo do sistema...")
            break



        else:
            print("Digite uma opção válida")





if __name__ == "__main__":
    menu_principal()
