#Exercício 2
import os
from datetime import datetime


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





def registrar_log(mensagem):
    # Garante que a pasta logs existe
    os.makedirs("logs", exist_ok=True)

    # Caminho do arquivo onde os logs serão salvos
    caminho_log = "logs/sistema.log"

    # Só verifica o último caractere se o arquivo existir e não estiver vazio
    if os.path.exists(caminho_log) and os.path.getsize(caminho_log) > 0:

        # Abre o arquivo em modo binário para ler o último caractere
        with open(caminho_log, "rb") as arquivo:

            # Move o cursor para o último caractere do arquivo
            arquivo.seek(-1, os.SEEK_END)

            # Lê o último caractere
            ultimo_caractere = arquivo.read(1)

        # Se o último caractere não for quebra de linha
        if ultimo_caractere != b"\n":

            # Abre o arquivo em modo append e adiciona uma quebra de linha
            with open(caminho_log, "a", encoding="utf-8") as arquivo:
                arquivo.write("\n")

    # Pega a data e hora atual formatada
    data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Abre o arquivo em modo append e escreve o novo log
    with open(caminho_log, "a", encoding="utf-8") as arquivo:
        arquivo.write(f"[{data_hora}] {mensagem}\n")






def mostrar_logs():
    try:
        with open("logs/sistema.log", "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read()


            if not conteudo:
                print("Nenhum log registrado ainda.")
                return


            print(conteudo)



    except FileNotFoundError:
        print("Nenhum log encontrado")