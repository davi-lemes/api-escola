# Testa se rejeita email repetido
def test_reject_duplicate_email(client):
    first_response = client.post('/students/', json={
        'name': 'Davi',
        'email': 'davi@example.com'
    })
    assert first_response.status_code == 201

    second_response = client.post('/students/', json={
        'name': 'Carlos',
        'email': 'DAVI@EXAMPLE.COM'
    })
    assert second_response.status_code == 409
    assert second_response.json()['detail'] == 'Email já cadastrado'

# Testa se rejeita excluir aluno com matrículas
def test_reject_delete_student_with_enrollments(client, enrollment_data):
    enrollment_response = client.post('/enrollments/', json={
        'student_id': enrollment_data['student_id'],
        'class_id': enrollment_data['class_id']
    })

    assert enrollment_response.status_code == 201

    response = client.delete(f'/students/{enrollment_data["student_id"]}')

    assert response.status_code == 409
    assert response.json()['detail'] == 'Aluno possui matrículas cadastradas'

# Testa se excluir o aluno também exclui o perfil
def test_delete_student_deletes_profile(client):
    student_id = client.post('/students/', json={
        'name': 'Davi',
        'email': 'davi@example.com'
    }).json()['id']
    profile_id = client.post('/profiles/', json={
        'birthdate': '2005-05-14',
        'student_id': student_id
    }).json()['id']

    first_response = client.delete(f'/students/{student_id}')

    assert first_response.status_code == 204

    second_response = client.get(f'/profiles/{profile_id}')

    assert second_response.status_code == 404
    assert second_response.json()['detail'] == 'Perfil não encontrado'