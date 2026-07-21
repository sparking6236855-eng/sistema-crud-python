# Sistema CRUD em Python com SQLite

Projeto de terminal para gerenciar clientes e produtos. Esta versão consolida o sistema em uma única persistência SQLite e separa banco, regras de clientes, produtos, histórico, relatórios, logs e migrações.

## Funcionalidades

### Clientes

- Cadastrar e listar clientes
- Buscar por e-mail ou nome parcial
- Alterar idade e e-mail
- Ativar ou inativar cliente com modo de simulação
- Registrar e consultar histórico de status
- Listar clientes ativos ou inativos
- Remover cliente

### Produtos

- Cadastrar, listar e buscar produtos
- Atualizar nome, preço e estoque
- Adicionar ou subtrair estoque
- Impedir estoque negativo
- Remover produto

### Sistema

- Banco SQLite criado automaticamente
- Logs das ações importantes
- Relatórios de clientes e estoque
- Migração dos antigos arquivos JSON
- Testes automatizados com `pytest`

## Estrutura

```text
sistema_crud/
├── data/
│   └── legado/
│       ├── clientes_novos.json
│       └── produtos_novos.json
├── logs/
│   ├── __init__.py
│   └── logs.py
├── tests/
│   ├── conftest.py
│   ├── test_clientes.py
│   ├── test_produtos.py
│   ├── test_relatorios.py
│   └── test_utils.py
├── banco.py
├── clientes.py
├── historico.py
├── main.py
├── migracoes.py
├── produtos.py
├── relatorios.py
├── utils.py
├── pyproject.toml
├── requirements-dev.txt
├── testes_manuais.md
└── README.md
```

## Como executar

Requer Python 3.11 ou superior.

```bash
python main.py
```

Na primeira execução, o arquivo `sistema.db` é criado automaticamente.

## Migrar os dados antigos de JSON

Os antigos arquivos JSON foram preservados em `data/legado/`. Para importá-los para o SQLite sem duplicar registros:

```bash
python migracoes.py
```

## Executar os testes

Instale a dependência de desenvolvimento:

```bash
python -m pip install -r requirements-dev.txt
```

Execute:

```bash
python -m pytest
```

## Arquivos que não devem ser enviados ao GitHub

O `.gitignore` exclui automaticamente:

- `sistema.db`
- arquivos de log
- `__pycache__`
- `.pytest_cache`
- ambientes virtuais
- arquivos `.zip` e `.7z`
- arquivos `.env`

## Organização adotada

- `main.py`: somente inicialização e menu principal
- `banco.py`: conexão e criação das tabelas
- `clientes.py`: CRUD e status de clientes
- `produtos.py`: CRUD e estoque de produtos
- `historico.py`: consulta ao histórico de status
- `relatorios.py`: consultas consolidadas
- `logs/logs.py`: registro e leitura de logs
- `migracoes.py`: importação dos dados JSON antigos
- `utils.py`: validações e entradas reutilizáveis
