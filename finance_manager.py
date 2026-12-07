transactions = [ # declara que é uma lista
]


while True:
    transaction = { # declara que é um dicionário
    "description": "",
    "amount": 0.0,
    }
    description = input("Digite a descrição da transação: ") # recebe o input do usuário e armazena na variável description
    amount = float(input("Digite o valor da transação: ")) # recebe o input do usuário, converte pra float e armazena na variável amount
    transaction["description"] = description # passa o valor da variável description para a chave do dicionário transaction
    transaction["amount"] = amount # passa o valor da variável amount para a chave do dicionário transaction

    # adiciona o dicionário transaction à lista transactions
    transactions.append(transaction)

    new_transaction = input("Deseja fazer um novo registro?").upper() # pergunta de um novo registro
    
    while new_transaction != "S" and new_transaction != "N": # loop pra verificação de novo registro
        new_transaction = input("Por favor escolha uma opção válida.").upper()
            
    if new_transaction == "S": # if pra voltar
        continue
    elif new_transaction == "N": # elseif pra terminar
         break




# loop para percorrer cada descrição de transação na lista
for current_transaction in transactions:
    print(current_transaction["description"], current_transaction["amount"]) # traz a descrição e o valorde cada transação na lista transactions


