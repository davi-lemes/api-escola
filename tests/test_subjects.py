# Testa se rejeita o nome de matéria duplicado
def test_reject_duplicate_subject_name(client):
    first_response = client.post('/subjects/', json={'name': 'Matemática'})
    assert first_response.status_code == 201

    second_response = client.post('/subjects/', json={'name': 'MATEMÁTICA'})
    assert second_response.status_code == 409

# Testa se rejeita a carga horária em zero
def test_reject_zero_workload(client):
    response = client.post('/subjects/', json={'name': 'Matemática','workload': 0})

    assert response.status_code == 422

# Testa se atualiza a matéria mantendo o mesmo nome
def test_update_subject_keeping_same_name(client):
    create_response = client.post('/subjects/', json={'name': 'Matemática', 'workload': 30})
    subject_id = create_response.json()['id']

    response = client.put(f'/subjects/{subject_id}', json={'name': 'Matemática', 'workload': 60})

    assert response.status_code == 200
    assert response.json()['workload'] == 60

# Testa se rejeita a exclusão de matéria com turmas
def test_reject_delete_subject_with_classes(client):
    subject_id = client.post('/subjects/', json={'name': 'Matemática'}).json()['id']
    teacher_id = client.post('/teachers/', json={'name': 'Ana'}).json()['id']

    class_response = client.post('/classes/', json={
        'subject_id': subject_id,
        'teacher_id': teacher_id,
        'semester': '2027/1'
    })
    assert class_response.status_code == 201

    response = client.delete(f'/subjects/{subject_id}')

    assert response.status_code == 409
    assert response.json()['detail'] == 'Matéria possui turmas cadastradas'

# Testa se rejeita carga horária muito grande
def test_reject_too_large_workload(client):
    response = client.post('/subjects/', json={
        'name': 'Matemática',
        'workload': 99999999999
    })

    assert response.status_code == 422