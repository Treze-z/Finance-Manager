transactions = [ # declara que é uma lista
    { # declara que é um dicionário
        "description": "Compra de supermercado",
        "amount": 275.00,
        "category": "Alimentação",
        "type": "Despesa",
        "payment_method": "Pix",
        "date": "2026-12-06"
    }
]
transaction = {
    "description": "",
    "amount": 0.0,
}

description = input("Digite a descrição da transação: ")
amount = float(input("Digite o valor da transação: "))
transaction["description"] = description
transaction["amount"] = amount
print(transaction)


# loop para percorrer cada descrição de transação na lista

for transaction in transactions:
    print(transaction["description"])


