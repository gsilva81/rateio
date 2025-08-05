import requests
import json

BASE_URL = "http://127.0.0.1:5000"

# Helper para imprimir respostas
def print_response(response):
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response JSON: {response.json()}")
    except requests.exceptions.JSONDecodeError:
        print(f"Response Text: {response.text}")
    print("---")

# Dados de teste
user_data = {
    "username": "test_user_api",
    "department": "API Test Dept",
    "cost_center": "API CC123",
    "unit": "API Unit X"
}
cost_item_data = {
    "name": "Test Service API",
    "total_value": 200.00
}

user_id = None
cost_item_id = None

print("### Iniciando Testes da API de Rateio ###\n")

# 1. Testes de Usuários
print("--- Testando Endpoints de Usuários ---")
# Adicionar usuário
print("Adicionando usuário...")
response_add_user = requests.post(f"{BASE_URL}/users", json=user_data)
print_response(response_add_user)
if response_add_user.status_code == 201:
    user_id = response_add_user.json().get("id")
    print(f"Usuário criado com ID: {user_id}")
elif response_add_user.status_code == 409: # Usuário já existe de um teste anterior
    print("Usuário 'test_user_api' já existe. Tentando obter ID...")
    users_response = requests.get(f"{BASE_URL}/users")
    if users_response.status_code == 200:
        for u in users_response.json():
            if u['username'] == user_data['username']:
                user_id = u['id']
                print(f"ID do usuário existente encontrado: {user_id}")
                break
    if not user_id:
        print("Não foi possível obter o ID do usuário existente. Abortando testes de associação.")
else:
    print("Falha ao adicionar usuário. Abortando testes dependentes.")

# Listar usuários
if user_id:
    print("Listando usuários...")
    response_get_users = requests.get(f"{BASE_URL}/users")
    print_response(response_get_users)

# 2. Testes de Itens de Custo
print("\n--- Testando Endpoints de Itens de Custo ---")
# Adicionar item de custo
print("Adicionando item de custo...")
response_add_cost_item = requests.post(f"{BASE_URL}/cost_items", json=cost_item_data)
print_response(response_add_cost_item)
if response_add_cost_item.status_code == 201:
    cost_item_id = response_add_cost_item.json().get("id")
    print(f"Item de custo criado com ID: {cost_item_id}")
elif response_add_cost_item.status_code == 409: # Item já existe
    print("Item de custo 'Test Service API' já existe. Tentando obter ID...")
    cost_items_response = requests.get(f"{BASE_URL}/cost_items")
    if cost_items_response.status_code == 200:
        for item in cost_items_response.json():
            if item['name'] == cost_item_data['name']:
                cost_item_id = item['id']
                print(f"ID do item de custo existente encontrado: {cost_item_id}")
                break
    if not cost_item_id:
        print("Não foi possível obter o ID do item de custo existente. Abortando testes de associação.")
else:
    print("Falha ao adicionar item de custo. Abortando testes dependentes.")

# Listar itens de custo
if cost_item_id:
    print("Listando itens de custo...")
    response_get_cost_items = requests.get(f"{BASE_URL}/cost_items")
    print_response(response_get_cost_items)

# 3. Testes de Associações e Rateio
if user_id and cost_item_id:
    print("\n--- Testando Endpoints de Associações e Rateio ---")
    association_data = {"user_id": user_id, "cost_item_id": cost_item_id}
    # Associar usuário ao item de custo
    print("Associando usuário ao item de custo...")
    response_associate = requests.post(f"{BASE_URL}/associate", json=association_data)
    print_response(response_associate)

    # Listar associações
    print("Listando associações...")
    response_get_associations = requests.get(f"{BASE_URL}/associations")
    print_response(response_get_associations)

    # Visualizar rateio
    print("Visualizando rateio...")
    response_get_rateio = requests.get(f"{BASE_URL}/rateio/all")
    print_response(response_get_rateio)
    if response_get_rateio.status_code == 200:
        report = response_get_rateio.json()
        found_item_in_report = False
        for item_report in report:
            if item_report.get("cost_item_id") == cost_item_id:
                found_item_in_report = True
                print(f"Relatório para o item {cost_item_id}: {item_report}")
                if item_report.get("number_of_users") == 1 and item_report.get("cost_per_user") == cost_item_data["total_value"]:
                    print("Cálculo de rateio para 1 usuário CORRETO.")
                else:
                    print("Cálculo de rateio para 1 usuário INCORRETO ou item não encontrado como esperado.")
                break
        if not found_item_in_report:
            print(f"Item de custo {cost_item_id} não encontrado no relatório de rateio.")

    # Desassociar usuário do item de custo
    print("Desassociando usuário do item de custo...")
    response_delete_association = requests.delete(f"{BASE_URL}/associate/{user_id}/{cost_item_id}")
    print_response(response_delete_association)

    # Listar associações novamente para confirmar remoção
    print("Listando associações após desassociar...")
    response_get_associations_after_delete = requests.get(f"{BASE_URL}/associations")
    print_response(response_get_associations_after_delete)
else:
    print("\nSkipping testes de Associação e Rateio devido a falhas anteriores na criação de usuário ou item de custo.")

# 4. Limpeza (Excluir itens criados)
if cost_item_id:
    print("\n--- Limpeza: Excluindo Item de Custo ---")
    response_delete_cost_item = requests.delete(f"{BASE_URL}/cost_items/{cost_item_id}")
    print_response(response_delete_cost_item)

if user_id:
    print("\n--- Limpeza: Excluindo Usuário ---")
    response_delete_user = requests.delete(f"{BASE_URL}/users/{user_id}")
    print_response(response_delete_user)

print("\n### Testes da API de Rateio Concluídos ###")


