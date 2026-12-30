# Testa se rejeita segundo perfil do mesmo aluno
def test_reject_second_profile(client):
    student_id = client.post('/students/', json={
        'name': 'Davi',
        'email': 'davi@example.com'
    }).json()['id']

    first_response = client.post('/profiles/', json={
        'birthdate': '2005-05-14',
        'student_id': student_id
    })
    assert first_response.status_code == 201

    second_response = client.post('/profiles/', json={
        'birthdate': '2010-03-25',
        'student_id': student_id
    })
    assert second_response.status_code == 409
    assert second_response.json()['detail'] == 'Perfil de aluno já existente'

# Testa se rejeita datas de nascimento no futuro
def test_reject_future_birthdate(client):
    student_id = client.post('/students/', json={
        'name': 'Davi',
        'email': 'davi@example.com'
    }).json()['id']

    response = client.post('/profiles/', json={
        'birthdate': '2045-07-10',
        'student_id': student_id
    })

    assert response.status_code == 422