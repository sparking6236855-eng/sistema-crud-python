#Exercício 3


from utils import validar_email, email_ja_cadastrado, pedir_inteiro, confirmar_acao, registrar_log
import json




def carregar_clientes():
    try:
        with open("data/clientes_novos.json", "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)

    except FileNotFoundError:
        return []


    except json.JSONDecodeError:
        print("Erro: o arquivo JSON está inválido")
        return []





def salvar_clientes(meus_clientes):
    with open("data/clientes_novos.json", "w", encoding="utf-8") as arquivo:
        json.dump(meus_clientes, arquivo, indent=4, ensure_ascii=False)



clientes = carregar_clientes()








def encontrar_cliente(nome, lista_clientes):
    for cliente in lista_clientes:
        if cliente['nome'].lower() == nome.lower():
            return cliente


    return None






def mostrar_cliente(cliente):
    print(f"Nome: {cliente['nome']} | Idade: {cliente['idade']} | Email: {cliente['email']}")






def listar_clientes():
    if len(clientes) == 0:
        print("Nenhum cliente cadastrado")
        return

    for cliente in clientes:
        mostrar_cliente(cliente)





def cadastrar_cliente():
    nome = input("Digite seu nome: ").strip().title()

    if not nome:
        print("Nome inválido")
        return


    cliente = encontrar_cliente(nome, clientes)


    if cliente is not None:
        print("Cliente já cadastrado")
        return







    email = input("Digite seu email: ").strip().lower()


    if not validar_email(email):
        print("Digite um email válido")
        return


    if email_ja_cadastrado(email, clientes):
        print("Email já cadastrado por outro(a) cliente no sistema")
        return



    idade = pedir_inteiro("Digite sua idade: ")


    if idade is None:
        return



    if idade < 0:
        print("Digite uma idade válida")
        return







    novo_cliente = {
        "nome": nome,
        "idade": idade,
        "email": email
    }


    clientes.append(novo_cliente)
    salvar_clientes(clientes)
    registrar_log(f"Cliente cadastrado: {nome}")
    print("Cliente novo cadastrado com sucesso")





def buscar_cliente():
    nome = input("Digite o nome: ").title().strip()

    if not nome:
        print("Digite o nome do cliente")
        return


    cliente = encontrar_cliente(nome, clientes)

    if cliente is None:
        print("Cliente não cadastrado no sistema")
        return



    print("\nCliente encontrado:")
    mostrar_cliente(cliente)





def alterar_idade():
    nome = input("Digite seu nome: ").title().strip()

    if not nome:
        print("Nome inválido")
        return


    cliente = encontrar_cliente(nome, clientes)


    if cliente is None:
        print("Cliente não cadastrado")
        return


    idade = pedir_inteiro("Digite sua nova idade: ")


    if idade is None:
        return


    if idade <= 0:
        print("Digite um valor válido")
        return





    cliente['idade'] = idade
    salvar_clientes(clientes)
    registrar_log(f"Idade alterada do cliente: {cliente['nome']} para {idade}")

    print("Idade alterada com sucesso")







def remover_cliente():
    nome = input("Digite o nome: ").strip().title()

    if not nome:
        print("Nome inválido")
        return

    cliente = encontrar_cliente(nome, clientes)


    if cliente is None:
        print("Cliente não cadastrado no sistema")
        return



    nome_cliente = cliente['nome']



    if not confirmar_acao("Tem certeza que deseja remover o(a) cliente? (s/n): "):
        print("Remoção cancelada.")
        return



    clientes.remove(cliente)
    salvar_clientes(clientes)
    registrar_log(f"Cliente removido: {nome_cliente}")



    print("Cliente removido com sucesso")





def alterar_email():
    nome = input("Digite o nome: ").title().strip()


    if not nome:
        print("Nome inválido")
        return


    cliente = encontrar_cliente(nome, clientes)


    if cliente is None:
        print("Cliente não encontrado")
        return







    novo_email = input("Digite seu novo email: ").strip().lower()


    if not novo_email:
        print("Digite seu email")
        return


    if not validar_email(novo_email):
        print("Digite um email válido")
        return


    ja_cadastrado = email_ja_cadastrado(novo_email, clientes, cliente)


    if ja_cadastrado:
        print("Email já cadastrado no sistema")
        return




    cliente['email'] = novo_email
    salvar_clientes(clientes)
    registrar_log(f"Email alterado do cliente: {cliente['nome']}")


    print("Email alterado com sucesso")







def menu_de_clientes():
    while True:
        print("\n=====MENU DE CLIENTES=====")
        print("1 - Cadastrar Cliente"
              "\n2 - Listar Clientes"
              "\n3 - Buscar Cliente"
              "\n4 - Alterar Idade"
              "\n5 - Remover Cliente"
              "\n6 - Alterar Email"
              "\n7 - Voltar")


        try:
            opcao = int(input("Digite uma das opções acima: "))


        except ValueError:
            print("Digite somente as opções do menu")
            continue


        if opcao == 1:
            cadastrar_cliente()


        elif opcao == 2:
            listar_clientes()


        elif opcao == 3:
            buscar_cliente()


        elif opcao == 4:
            alterar_idade()


        elif opcao == 5:
            remover_cliente()


        elif opcao == 6:
            alterar_email()


        elif opcao == 7:
            print("Voltando ao menu principal...")
            break


        else:
            print("Digite somente opções do menu ")
            continue





