#Exercício 4
from utils import pedir_float, pedir_inteiro, confirmar_acao, registrar_log
import json

def carregar_produtos():
    try:
        with open("data/produtos_novos.json", "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)


    except FileNotFoundError:
        return []


    except json.JSONDecodeError:
        print("Erro: o arquivo JSON está inválido")
        return []





def salvar_produtos(meus_produtos):
    with open("data/produtos_novos.json", "w", encoding="utf-8") as arquivo:
        json.dump(meus_produtos, arquivo, indent=4, ensure_ascii=False)



produtos = carregar_produtos()






def encontrar_produto(nome, lista_de_produtos):
    for produto in lista_de_produtos:
        if produto['nome'].lower() == nome.lower():
            return produto


    return None




def mostrar_produto(produto):
    print(f"Nome: {produto['nome']} | Preço: R$ {produto['preco']:.2f} | Estoque: {produto['estoque']}")






def listar_produtos():
    if len(produtos) == 0:
        print("Nenhum produto cadastrado")
        return


    for produto in produtos:
        mostrar_produto(produto)







def cadastrar_produto():
    nome = input("Digite o nome do produto: ").strip().title()


    if not nome:
        print("Nome inválido")
        return

    produto = encontrar_produto(nome, produtos)


    if produto is not None:
        print("Produto já cadastrado no sistema")
        return


    preco = pedir_float("Digite o preço: ")


    if preco is None:
        return



    if preco <= 0:
        print("Digite um valor válido")
        return






    estoque = pedir_inteiro("Digite o estoque: ")



    if estoque is None:
        return

    if estoque < 0:
        print("Digite um estoque válido para cadastrar")
        return






    novo_produto = {
        "nome": nome,
        "preco": preco,
        "estoque": estoque
    }




    produtos.append(novo_produto)
    salvar_produtos(produtos)
    registrar_log(f"Produto cadastrado: {nome}")

    print("Produto cadastrado com sucesso")







def buscar_produto():
    nome = input("Digite o nome do produto: ").strip().title()

    if not nome:
        print("Nome inválido")
        return


    produto = encontrar_produto(nome, produtos)


    if produto is None:
        print("Produto não cadastrado")
        return


    print("Produto encontrado:")
    mostrar_produto(produto)







def alterar_estoque_adicionando():
    nome = input("Digite o nome do produto: ").strip().title()

    if not nome:
        print("Nome inválido")
        return


    produto = encontrar_produto(nome, produtos)


    if produto is None:
        print("Produto não cadastrado no sistema")
        return




    adicionar_ao_estoque = pedir_inteiro("Digite a quantidade para adicionar: ")


    if adicionar_ao_estoque is None:
        return


    if adicionar_ao_estoque <= 0:
        print("Digite um valor válido")
        return



    produto['estoque'] += adicionar_ao_estoque


    salvar_produtos(produtos)
    registrar_log(f"Estoque adicionado ao produto: {produto['nome']} | Quantidade: {adicionar_ao_estoque}")

    print("Estoque atualizado com sucesso:")
    mostrar_produto(produto)









def alterar_estoque_subtraindo():
    nome = input("Digite o nome do produto: ").strip().title()

    if not nome:
        print("Nome inválido")
        return


    produto = encontrar_produto(nome, produtos)


    if produto is None:
        print("Produto não cadastrado no sistema")
        return




    subtrair_do_estoque = pedir_inteiro("Digite a quantidade para subtrair: ")


    if subtrair_do_estoque is None:
        return


    if subtrair_do_estoque <= 0:
        print("Digite um valor válido")
        return


    if subtrair_do_estoque > produto['estoque']:
        print("Erro. Não existe estoque suficiente")
        return




    produto['estoque'] -= subtrair_do_estoque


    salvar_produtos(produtos)
    registrar_log(f"Estoque subtraído do produto: {produto['nome']} | Quantidade: {subtrair_do_estoque}")

    print("Estoque atualizado com sucesso:")
    mostrar_produto(produto)







def remover_produto():
    nome = input("Digite o nome do produto: ").strip().title()

    if not nome:
        print("Nome inválido")
        return


    produto = encontrar_produto(nome, produtos)

    if produto is None:
        print("Produto não cadastrado no sistema")
        return


    produto_nome = produto['nome']


    if not confirmar_acao("Tem certeza que deseja remover o produto? (s/n): "):
        print("Remoção cancelada.")
        return


    produtos.remove(produto)
    salvar_produtos(produtos)
    registrar_log(f"Produto removido: {produto_nome}")

    print("Produto removido com sucesso")







def menu_de_produtos():
    while True:
        print("\n=====MENU DE PRODUTOS=====")
        print("1 - Cadastrar Produto"
              "\n2 - Listar Produtos"
              "\n3 - Buscar Produto"
              "\n4 - Alterar Estoque Adicionando"
              "\n5 - Alterar Estoque Subtraindo"
              "\n6 - Remover Produto"
              "\n7 - Voltar")



        try:
            opcao = int(input("Digite uma das opções acima: "))

        except ValueError:
            print("Digite umas das opções válidas do menu")
            continue



        if opcao == 1:
            cadastrar_produto()



        elif opcao == 2:
            listar_produtos()


        elif opcao == 3:
            buscar_produto()


        elif opcao == 4:
            alterar_estoque_adicionando()


        elif opcao == 5:
            alterar_estoque_subtraindo()


        elif opcao == 6:
            remover_produto()


        elif opcao == 7:
            print("Voltando ao menu principal...")
            break


        else:
            print("Digite uma opção válida")
            continue





