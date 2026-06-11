RELATÓRIO DE TESTES — DIA 23

1. Cadastro de cliente válido:
   Status: passou
   Observação: O sistema aceitou os dados corretos do cliente, cadastrou na lista e salvou as informações corretamente.

2. Cliente com nome vazio:
   Status: passou
   Observação: O sistema identificou que o nome estava vazio e bloqueou o cadastro, exibindo uma mensagem de erro.

3. Cliente duplicado:
   Status: passou
   Observação: O sistema verificou que o cliente já existia e impediu o cadastro duplicado.

4. Email inválido:
   Status: passou
   Observação: O sistema recusou o email por não atender às regras de validação, como conter “@” e “.”.

5. Email duplicado:
   Status: passou
   Observação: O sistema identificou que o email já estava cadastrado em outro cliente e impediu a duplicidade.

6. Idade inválida:
   Status: passou
   Observação: O sistema bloqueou idades inválidas, como valores negativos, texto ou dados fora do padrão esperado.

7. Buscar cliente existente:
   Status: passou
   Observação: O sistema encontrou corretamente o cliente cadastrado e exibiu suas informações.

8. Buscar cliente inexistente:
   Status: passou
   Observação: O sistema não encontrou o cliente informado e exibiu a mensagem “Cliente não encontrado”.

9. Alterar idade:
   Status: passou
   Observação: O sistema encontrou o cliente, validou a nova idade, atualizou o valor e salvou a alteração.

10. Alterar email:
    Status: passou
    Observação: O sistema permitiu alterar o email quando ele era válido e não pertencia a outro cliente.

11. Remover cliente cancelando:
    Status: passou
    Observação: O sistema pediu confirmação antes de remover e manteve o cliente cadastrado quando a remoção foi cancelada.

12. Remover cliente confirmando:
    Status: passou
    Observação: O sistema removeu o cliente corretamente após a confirmação e atualizou a lista de clientes.

13. Cadastro de produto válido:
    Status: passou
    Observação: O sistema aceitou nome, preço e estoque válidos, cadastrou o produto e salvou os dados corretamente.

14. Produto duplicado:
    Status: passou
    Observação: O sistema identificou que o produto já existia e impediu um novo cadastro com o mesmo nome.

15. Preço com vírgula:
    Status: passou
    Observação: O sistema aceitou o preço digitado com vírgula, converteu corretamente para ponto e salvou como número decimal.

16. Estoque negativo:
    Status: passou
    Observação: O sistema bloqueou o cadastro ou alteração de estoque com valor negativo.

17. Subtrair estoque maior que disponível:
    Status: passou
    Observação: O sistema impediu a saída de uma quantidade maior do que o estoque disponível.

18. Remover produto cancelando:
    Status: passou
    Observação: O sistema pediu confirmação antes de remover e manteve o produto cadastrado quando a operação foi cancelada.

19. Remover produto confirmando:
    Status: passou
    Observação: O sistema removeu o produto corretamente após a confirmação e salvou a lista atualizada.

20. Persistência JSON:
    Status: passou
    Observação: O sistema salvou os dados no arquivo JSON e manteve as informações mesmo após fechar e executar o programa novamente.
