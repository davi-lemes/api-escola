# Testa a criação do professor
def test_create_teacher(client):
    response = client.post('/teachers/', json={'name': 'Ana'})

    assert response.status_code == 201
    assert response.json()['name'] == 'Ana'

# Testa se rejeita o nome em branco
def test_reject_blank_name(client):
    response = client.post('/teachers/', json={'name': '  '})

    assert response.status_code == 422

# Testa que buscar professor inexistente retorna 404
def test_get_missing_teacher_returns_404(client):
    response = client.get('/teachers/999')

    assert response.status_code == 404
    assert response.json()['detail'] == 'Professor não encontrado'

# Testa se rejeita a exclusão de um professor com turmas
def test_reject_delete_teacher_with_classes(client, enrollment_data):
    response = client.delete(f'/teachers/{enrollment_data["teacher_id"]}')

    assert response.status_code == 409
    assert response.json()['detail'] == 'Professor possui turmas cadastradas'

# Testa se atualiza o nome
def test_update_teacher(client, enrollment_data):
    response = client.put(f'/teachers/{enrollment_data["teacher_id"]}', json={
        'name': 'Alana'
    })
    assert response.status_code == 200
    assert response.json()['name'] == 'Alana'

# Testa se exclui o professor
def test_delete_teacher(client):
    teacher_id = client.post('/teachers/', json={'name': 'Ana'}).json()['id']
    first_response = client.delete(f'/teachers/{teacher_id}')

    assert first_response.status_code == 204

    second_response = client.get(f'/teachers/{teacher_id}')

    assert second_response.status_code == 404
    assert second_response.json()['detail'] == 'Professor não encontrado'