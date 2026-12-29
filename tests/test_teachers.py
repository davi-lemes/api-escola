def test_create_teacher(client):
    response = client.post('/teachers/', json={'name': 'Ana'})

    assert response.status_code == 201
    assert response.json()['name'] == 'Ana'

def test_reject_blank_name(client):
    response = client.post('/teachers/', json={'name': '  '})

    assert response.status_code == 422

def test_get_missing_teacher_returns_404(client):
    response = client.get('/teachers/999')

    assert response.status_code == 404
    assert response.json()['detail'] == 'Professor não encontrado'