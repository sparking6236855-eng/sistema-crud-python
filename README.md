# Sistema CRUD Modular em Python

Projeto de terminal desenvolvido em Python para praticar CRUD, modularização, persistência em JSON, validações, tratamento de erros e testes manuais.

O sistema permite gerenciar clientes e produtos por meio de menus no terminal, salvando os dados em arquivos JSON.

## Funcionalidades

### Clientes

- Cadastrar cliente
- Listar clientes
- Buscar cliente
- Alterar idade
- Alterar e-mail
- Remover cliente com confirmação
- Validar nome, idade e e-mail
- Bloquear cliente duplicado
- Bloquear e-mail duplicado

### Produtos

- Cadastrar produto
- Listar produtos
- Buscar produto
- Adicionar estoque
- Subtrair estoque
- Remover produto com confirmação
- Validar preço e estoque
- Bloquear produto duplicado
- Impedir subtração maior que o estoque disponível

## Tecnologias usadas

- Python
- JSON
- Git e GitHub
- Terminal / linha de comando
- Modularização com múltiplos arquivos

## Estrutura do projeto

```text
sistema_crud/
│
├── data/
│   ├── clientes_novos.json
│   └── produtos_novos.json
│
├── logs/
│   └── sistema.log
│
├── tests/
│   ├── test_utils.py
│   ├── test_clientes.py
│   └── test_produtos.py
│
├── __init__.py
├── main.py
├── clientes.py
├── produtos.py
├── utils.py
├── testes_manuais.md
├── README.md
└── .gitignore
```




### Como executar

1.Clone ou baixe o projeto.

2.Abra a pasta no terminal.

3.Execute: 
```bash
python main.py
```






## Menus do sistema

# Menu principal
- 1 - Clientes
- 2 - Produtos
- 3 - Sair



## Menu de clientes
- 1 - Cadastrar Cliente
- 2 - Listar Clientes
- 3 - Buscar Cliente
- 4 - Alterar Idade
- 5 - Remover Cliente
- 6 - Alterar Email
- 7 - Voltar




## Menu de produtos
- 1 - Cadastrar Produto
- 2 - Listar Produtos
- 3 - Buscar Produto
- 4 - Alterar Estoque Adicionando
- 5 - Alterar Estoque Subtraindo
- 6 - Remover Produto
- 7 - Voltar




### Validações implementadas

- Nome vazio bloqueado
- E-mail inválido bloqueado
- E-mail duplicado bloqueado
- Cliente duplicado bloqueado
- Produto duplicado bloqueado
- Idade inválida bloqueada
- Preço inválido bloqueado
- Estoque negativo bloqueado
- Subtração maior que o estoque bloqueada
- Remoção com confirmação
- Tratamento para arquivo JSON inválido


## Persistência de dados

### Os dados são salvos na pasta data/ em arquivos JSON:

- data/clientes_novos.json
- data/produtos_novos.json 


.Assim, os cadastros continuam salvos mesmo após fechar o programa.

## Testes manuais

O projeto possui um arquivo testes_manuais.md com checklist de testes realizados.

### Principais testes:

- Cadastro válido
- Cadastro duplicado
- E-mail inválido
- Idade inválida
- Remoção cancelada
- Remoção confirmada
- Preço com vírgula
- Estoque negativo
- Subtração maior que o estoque
- Persistência em JSON


## O que aprendi com este projeto

- Criar um CRUD em Python
- Trabalhar com listas de dicionários
- Criar funções reutilizáveis
- Separar o projeto em módulos
- Salvar e carregar dados com JSON
- Criar validações de entrada
- Tratar erros com try/except
- Criar arquivo .gitignore
- Organizar arquivos em pasta data/
- Documentar testes manuais
- Publicar projeto no GitHub


## Próximas melhorias

- Criar logs de ações
- Melhorar a interface do terminal
- Criar testes automatizados
- Migrar de JSON para SQLite
- Criar uma versão com interface web



## Testes automatizados

O projeto possui testes automatizados com `pytest`.

Para executar os testes:

```bash
python -m pytest -v
```

### Foram criados testes para:

- validar_email()
- email_ja_cadastrado()
- encontrar_cliente()
- encontrar_produto()




E uma parte sobre logs:

```md
## Logs do sistema

O sistema registra ações importantes em `logs/sistema.log`, como:

- cadastro de cliente
- alteração de idade
- alteração de e-mail
- remoção de cliente
- cadastro de produto
- alteração de estoque
- remoção de produto