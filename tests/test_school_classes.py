import pytest

# Testa se rejeita turma repetida
def test_reject_duplicate_class(client, enrollment_data):
    response = client.post('/classes/', json={
        'subject_id': enrollment_data['subject_id'],
        'teacher_id': enrollment_data['teacher_id'],
        'semester': '2027/1'
    })

    assert response.status_code == 409
    assert response.json()['detail'] == 'Turma já cadastrada'

# Testa se rejeita semestres inválidos
@pytest.mark.parametrize('semester', ['2027/3', '2027-1', '27/1'])
def test_reject_invalid_semester(client, enrollment_data, semester):
    response = client.post('/classes/', json={
        'subject_id': enrollment_data['subject_id'],
        'teacher_id': enrollment_data['teacher_id'],
        'semester': semester
    })

    assert response.status_code == 422

# Testa se permite a troca de professor com matrículas
def test_allow_teacher_change_with_enrollments(client, enrollment_data):
    enrollment_response = client.post('/enrollments/', json={
        'student_id': enrollment_data['student_id'],
        'class_id': enrollment_data['class_id']
    })

    assert enrollment_response.status_code == 201

    teacher_id = client.post('/teachers/', json={'name': 'Alice'}).json()['id']

    response = client.put(f'/classes/{enrollment_data["class_id"]}', json={
        'subject_id': enrollment_data['subject_id'],
        'teacher_id': teacher_id,
        'semester': '2027/1'})

    assert response.status_code == 200
    assert response.json()['teacher']['name'] == 'Alice'

# Testa se rejeita trocar o semestre de turma que possui matrículas
def test_reject_semester_change_with_enrollments(client, enrollment_data):
    enrollment_response = client.post('/enrollments/', json={
        'student_id': enrollment_data['student_id'],
        'class_id': enrollment_data['class_id']
    })

    assert enrollment_response.status_code == 201

    response = client.put(f'/classes/{enrollment_data["class_id"]}', json={
        'subject_id': enrollment_data['subject_id'],
        'teacher_id': enrollment_data['teacher_id'],
        'semester': '2027/2'})

    assert response.status_code == 409
    assert response.json()['detail'] == 'Turma com matrículas: só é permitido trocar o professor'

    saved_class = client.get(f'/classes/{enrollment_data["class_id"]}').json()
    assert saved_class['semester'] == '2027/1'

# Testa se rejeita excluir turmas com matrículas
def test_reject_delete_class_with_enrollments(client, enrollment_data):
    enrollment_response = client.post('/enrollments/', json={
        'student_id': enrollment_data['student_id'],
        'class_id': enrollment_data['class_id']
    })

    assert enrollment_response.status_code == 201

    response = client.delete(f'/classes/{enrollment_data["class_id"]}')

    assert response.status_code == 409
    assert response.json()['detail'] == 'Turma possui matrículas cadastradas'