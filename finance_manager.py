transactions = [ # declara que é uma lista
]

income_categories = [
    "Salário",
    "Freelance",
    "Investimentos",
    "Vendas",
    "Cashback",
    "Outros"
]

expense_categories = [
    "Moradia",
    "Alimentação",
    "Transporte",
    "Saúde",
    "Educação",
    "Lazer",
    "Assinaturas",
    "Compras",
    "Outros"
]

while True:
    
    transaction = { # declara que é um dicionário
    "description": "",
    "amount": 0.0,
    "category": "",
    "type": ""
    }

    transaction_type = input("Seu registro é uma Receita ou uma Despesa?").upper()

    while transaction_type != "RECEITA" and transaction_type != "DESPESA":
        print("Por favor escolha uma opção válida.")
        transaction_type = input("Seu registro é uma Receita ou uma Despesa?").upper()

        # escolha de categoria do registro

    if transaction_type == "RECEITA":
        print("Escolha uma categoria:")
        for index, category in enumerate(income_categories, start=1): # esse for com o index e category traz a lista enumerada, o enumerate faz isso, o start faz ela aparecer do número 1 e não 0
            print(index, category)
        category_choice = int(input())
        selected_category = income_categories[category_choice -1] # faz o índice da lista começar pelo número 1 e não 0 / diferente do start do enumerate que só faz a demonstração
    elif transaction_type == "DESPESA":
        print("Escolha uma categoria:")
        for index, category in enumerate(expense_categories, start=1):
            print(index, category)
        category_choice = int(input())
        selected_category = expense_categories[category_choice -1]
    transaction["category"] = selected_category # passa o valor da variável selected_category para a chave do dicionário transaction
    transaction["type"] = transaction_type
        # descriçao e valor do registro

    description = input("Digite a descrição da transação: ") # recebe o input do usuário e armazena na variável description
    amount = float(input("Digite o valor da transação: ")) # recebe o input do usuário, converte pra float e armazena na variável amount
    transaction["description"] = description # passa o valor da variável description para a chave do dicionário transaction
    transaction["amount"] = amount # passa o valor da variável amount para a chave do dicionário transaction

    # adiciona o dicionário transaction à lista transactions
    transactions.append(transaction)

        # loop de novo registro

    new_transaction = input("Deseja fazer um novo registro?").upper() # pergunta de um novo registro
    
    while new_transaction != "S" and new_transaction != "N": # loop pra verificação de novo registro
        new_transaction = input("Por favor escolha uma opção válida.").upper()
            
    if new_transaction == "S": # if pra voltar
        continue
    elif new_transaction == "N": # elseif pra terminar
         break




# loop para percorrer cada descrição de transação na lista
for current_transaction in transactions:
    print(current_transaction["description"], current_transaction["amount"], current_transaction["category"], current_transaction["type"]) # traz a descrição, valor e categproa de cada transação na lista transactions


