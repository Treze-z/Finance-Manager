
categorias = ["Moradia", "Alimentação", "Transporte", "Lazer"]
movimentacoes = {
      "descricao": "Compra de supermercado",
      "valor": 250.00,
      "categoria": "Alimentação",
      "tipo": "Despesa"
  }



print(movimentacoes["descricao"])
movimentacoes["pagamento"] = "Pix"
movimentacoes["valor"] = 275.00

for chave, valor in movimentacoes.items():
    print(chave, valor)

saldo = 2500

if saldo > 0:
    print("Saldo positivo")
elif saldo == 0:
    print("Saldo zerado")
else:
    print("Saldo negativo")
