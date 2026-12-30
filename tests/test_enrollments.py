# Testa se rejeita uma matrícula duplicada
def test_reject_duplicate_enrollment(client, enrollment_data):
    enrollment = {'student_id': enrollment_data['student_id'], 'class_id': enrollment_data['class_id']}

    first_response = client.post('/enrollments/', json=enrollment)
    assert first_response.status_code == 201

    second_response = client.post('/enrollments/', json=enrollment)
    assert second_response.status_code == 409
    assert second_response.json()['detail'] == 'Aluno já matriculado nesta turma'

# Testa se rejeita a mesma matéria no mesmo semestre
def test_reject_same_subject_in_semester(client, enrollment_data):
    enrollment = {'student_id': enrollment_data['student_id'], 'class_id': enrollment_data['class_id']}

    first_response = client.post('/enrollments/', json=enrollment)
    assert first_response.status_code == 201

    teacher_id = client.post('/teachers/', json={'name': 'Cleiton'}).json()['id']
    class_id = client.post('/classes/', json={
        'subject_id': enrollment_data['subject_id'],
        'teacher_id': teacher_id,
        'semester': '2027/1'
    }).json()['id']

    second_response = client.post('/enrollments/', json={'student_id': enrollment_data['student_id'], 'class_id': class_id})

    assert second_response.status_code == 409
    assert second_response.json()['detail'] == 'Aluno já cursa essa matéria nesse semestre'

# Testa se permite a mesma matéria em outro semestre
def test_allow_same_subject_in_other_semester(client, enrollment_data):
    student_id = enrollment_data['student_id']

    first_response = client.post('/enrollments/', json={
        'student_id': student_id,
        'class_id': enrollment_data['class_id']
    })
    assert first_response.status_code == 201

    class_id = client.post('/classes/', json={
        'subject_id': enrollment_data['subject_id'],
        'teacher_id': enrollment_data['teacher_id'],
        'semester': '2027/2'
    }).json()['id']

    second_response = client.post('/enrollments/', json={
        'student_id': student_id,
        'class_id': class_id
    })
    assert second_response.status_code == 201

# Testa se rejeita a matrícula com aluno inexistente
def test_reject_enrollment_with_missing_student(client, enrollment_data):
    response = client.post('/enrollments/', json={'student_id': 999, 'class_id': enrollment_data['class_id']})

    assert response.status_code == 404
    assert response.json()['detail'] == 'Aluno não encontrado'

# Testa se permite matricular de novo após exclusão
def test_enroll_again_after_delete(client, enrollment_data):
    enrollment_id = client.post('/enrollments/', json={
        'student_id': enrollment_data['student_id'],
        'class_id': enrollment_data['class_id']
    }).json()['id']

    first_response = client.delete(f'/enrollments/{enrollment_id}')

    assert first_response.status_code == 204

    second_response = client.post('/enrollments/', json={
        'student_id': enrollment_data['student_id'],
        'class_id': enrollment_data['class_id']
    })

    assert second_response.status_code == 201