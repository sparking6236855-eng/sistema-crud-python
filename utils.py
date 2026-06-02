#Exercício 2



def validar_email(email):
    return "@" in email and "." in email



def email_ja_cadastrado(email, lista, cliente_atual=None):
    for cliente in lista:
        if cliente['email'].lower() == email.lower():
            if cliente_atual is not None and cliente == cliente_atual:
                continue

            return True


    return False




def pedir_inteiro(mensagem):
    try:
        return int(input(mensagem))
    except ValueError:
        print("Digite um número válido")
        return None





def pedir_float(mensagem):
    try:
        valor = input(mensagem).replace(",", ".")
        return float(valor)
    except ValueError:
        print("Digite um valor válido")
        return None






def confirmar_acao(mensagem):
    resposta = input(mensagem).strip().lower()
    return resposta == "s"