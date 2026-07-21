# Checklist de testes manuais

Execute `python main.py` e marque cada cenário depois de testar.

## Inicialização

- [ ] O banco é criado automaticamente quando `sistema.db` não existe.
- [ ] O menu principal exibe clientes, produtos, relatórios, logs e saída.
- [ ] Uma opção não numérica não encerra o programa.

## Clientes

- [ ] Cadastrar cliente com dados válidos.
- [ ] Bloquear e-mail inválido.
- [ ] Bloquear e-mail duplicado.
- [ ] Listar clientes em ordem alfabética.
- [ ] Buscar cliente por e-mail.
- [ ] Buscar cliente por nome parcial.
- [ ] Alterar idade.
- [ ] Alterar e-mail.
- [ ] Simular uma alteração de status sem modificar o banco.
- [ ] Executar uma alteração de status.
- [ ] Consultar o histórico da alteração de status.
- [ ] Listar somente clientes ativos ou inativos.
- [ ] Cancelar a remoção de um cliente.
- [ ] Confirmar a remoção de um cliente.

## Produtos

- [ ] Cadastrar produto com dados válidos.
- [ ] Bloquear nome duplicado.
- [ ] Bloquear preço menor ou igual a zero.
- [ ] Bloquear estoque negativo.
- [ ] Buscar produto por nome parcial.
- [ ] Atualizar nome, preço e estoque.
- [ ] Adicionar estoque.
- [ ] Subtrair estoque.
- [ ] Impedir retirada maior que o estoque disponível.
- [ ] Cancelar a remoção de um produto.
- [ ] Confirmar a remoção de um produto.

## Relatórios e logs

- [ ] Conferir totais e porcentagens de clientes.
- [ ] Conferir total de produtos, unidades e valor do estoque.
- [ ] Conferir se ações de escrita aparecem em `logs/sistema.log`.

## Migração

- [ ] Executar `python migracoes.py`.
- [ ] Confirmar que uma segunda execução não duplica clientes ou produtos.
