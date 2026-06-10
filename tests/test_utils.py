from utils import validar_email, email_ja_cadastrado




def test_validar_email_valido():
    assert validar_email("teste@gmail.com") == True



def test_validar_email_invalido_sem_arroba():
    assert validar_email("testegmail.com") == False



def test_validar_email_invalido_sem_ponto():
    assert validar_email("teste@gmailcom") == False



def test_email_ja_cadastrado_retorna_true():
    clientes = [
        {"nome": "Ana", "idade": 30, "email": "ana@gmail.com"},
        {"nome": "Pietro", "idade": 24, "email": "pietro@gmail.com"}
    ]


    resultado = email_ja_cadastrado("ana@gmail.com", clientes)


    assert resultado == True




def test_email_nao_cadastrado_retorna_false():
    clientes = [
        {"nome": "Ana", "idade": 30, "email": "ana@gmail.com"}
    ]


    resultado = email_ja_cadastrado("novo@gmail.com", clientes)


    assert resultado == False