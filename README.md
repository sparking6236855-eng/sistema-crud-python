# Sistema CRUD Modular em Python

Projeto de terminal desenvolvido em Python para praticar CRUD, modularização, persistência em JSON, validações e testes manuais.

## Funcionalidades

### Clientes
- Cadastrar cliente
- Listar clientes
- Buscar cliente
- Alterar idade
- Alterar e-mail
- Remover cliente com confirmação
- Validação de nome, idade e e-mail
- Bloqueio de cliente/e-mail duplicado

### Produtos
- Cadastrar produto
- Listar produtos
- Buscar produto
- Adicionar estoque
- Subtrair estoque
- Remover produto com confirmação
- Validação de preço e estoque
- Bloqueio de produto duplicado

## Tecnologias usadas

- Python
- JSON
- Modularização com múltiplos arquivos
- Terminal / linha de comando

## Estrutura do projeto

```text
sistema_crud/
│
|__data/
|   |__clientes_novos.json
|   |__produtos_novos.json
|
├── main.py
├── clientes.py
├── produtos.py
├── utils.py
├── clientes_novos.json
├── produtos_novos.json
└── testes_manuais.md
|__gitignore.            
```

## Como executar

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
- Estoque negativo bloqueado
- Preço inválido bloqueado
- Subtração maior que o estoque bloqueada
- Remoção com confirmação
- Persistência de dados


## Persistencia de dados
### Os dados são salvos na pasta 'data/' em arquivos JSON:

- data/clientes_novos.json
- data/produtos_novos.json 


.Assim, os cadastros continuam salvos mesmo após fechar o programa.

### Testes manuais

- O projeto possui um arquivo testes_manuais.md com checklist de testes realizados.

# Principais testes:

- Cadastro válido
- Cadastro duplicado
- E-mail inválido
- Idade inválida
- Remoção cancelada
- Remoção confirmada
- Preço com vírgula
- Estoque negativo
- Persistência em JSON

### O que aprendi com este projeto

- Criar CRUD em Python
- Trabalhar com listas de dicionários
- Usar funções para organizar código
- Separar o projeto em módulos
- Salvar e carregar dados com JSON
- Criar validações
- Tratar erros com try/except
- Testar manualmente o sistema


### Próximas melhorias

- Separar dados em uma pasta /data
- Criar logs de ações
- Melhorar mensagens do terminal
- Criar testes automatizados
- Migrar de JSON para SQLite futuramente