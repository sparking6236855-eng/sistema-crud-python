# Relatório de revisão do projeto

## Diagnóstico da versão recebida

1. O programa não iniciava porque `produtos.py` importava `registrar_log` de `utils.py`, embora a função estivesse em `logs/logs.py`.
2. O menu principal usava as funções antigas em JSON, enquanto as funções novas de status, histórico e relatórios usavam SQLite.
3. `banco.py` misturava conexão, criação de tabelas, CRUD de clientes e outro menu independente.
4. O banco recebido possuía a tabela `clientes`, mas ainda não possuía `produtos` nem `historico_status_clientes`.
5. O README descrevia apenas a versão JSON e não correspondia às atualizações existentes.
6. `logs/sistema.log` estava rastreado pelo Git.
7. O arquivo `README.zip`, caches do pytest, bytecode Python e a pasta `.git` estavam dentro do arquivo compactado.
8. Os testes não eram executados porque a importação de `produtos.py` falhava.

## Alterações realizadas

- SQLite passou a ser a única fonte de dados ativa.
- O banco é criado automaticamente ao iniciar o sistema.
- Clientes, produtos, histórico, relatórios, logs e migrações foram separados por responsabilidade.
- Os antigos JSON foram preservados em `data/legado/`.
- Foi criado um script de migração sem duplicação.
- O menu principal recebeu relatórios e logs.
- O menu de clientes recebeu status, histórico e filtros.
- O menu de produtos recebeu atualização completa do produto.
- Foram adicionados testes com banco e logs temporários.
- O `.gitignore` foi ampliado para impedir o envio de arquivos gerados.
- O README foi atualizado para refletir a versão SQLite.

## Como aplicar no repositório original

Não substitua nem apague a pasta `.git` do seu repositório atual. Antes de copiar a versão organizada, crie uma branch:

```bash
git switch -c reorganizacao-sqlite
```

Mova os arquivos antigos para a pasta de legado antes de copiar os novos arquivos:

```bash
mkdir -p data/legado
git mv data/clientes_novos.json data/legado/clientes_novos.json
git mv data/produtos_novos.json data/legado/produtos_novos.json
git mv testes_manuais.md data/legado/testes_manuais_json.md
```

No Windows PowerShell, `mkdir -p` pode ser substituído por:

```powershell
New-Item -ItemType Directory -Force data/legado
```

Depois, copie o conteúdo do pacote `sistema_crud_github_limpo` para dentro do repositório atual. Não copie a pasta externa como uma subpasta.

Remova o log antigo do rastreamento e apague o compactado antigo:

```bash
git rm --cached logs/sistema.log
git rm README.zip
```

O arquivo `sistema.db` pode continuar na sua máquina, mas está no `.gitignore` e não deve ser enviado ao GitHub.

Confira as mudanças:

```bash
git status
git diff
```

Execute os testes:

```bash
python -m pytest
```

Faça o commit somente depois de testar o menu manualmente:

```bash
git add .
git commit -m "Reorganiza CRUD e consolida persistência em SQLite"
git push -u origin reorganizacao-sqlite
```

Abra um Pull Request para `main` ou faça o merge somente quando estiver seguro.

## Validação da versão organizada

- Compilação dos módulos: aprovada.
- Testes automatizados: **26 testes aprovados**.
- Teste de navegação dos menus: aprovado.
- Integridade do SQLite: `ok`.
- Verificação de chaves estrangeiras: nenhuma inconsistência.
- Dados preservados após a migração: 8 clientes e 2 produtos.
