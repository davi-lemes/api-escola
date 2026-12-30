import os
import pytest
from dotenv import load_dotenv
from sqlalchemy.engine import make_url

load_dotenv()
url = make_url(os.environ['DATABASE_URL']).set(database='db_escola_test')
os.environ['DATABASE_URL'] = url.render_as_string(hide_password=False)

from fastapi.testclient import TestClient
from database import Base, engine
from main import app

@pytest.fixture
def client():
    assert engine.url.database == 'db_escola_test'

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with TestClient(app) as test_client:
        yield test_client
        
@pytest.fixture
def enrollment_data(client):
    subject_id = client.post('/subjects/', json={'name': 'Matemática'}).json()['id']
    teacher_id = client.post('/teachers/', json={'name': 'Ana'}).json()['id']
    student_id = client.post('/students/', json={'name': 'Davi', 'email': 'davi@example.com'}).json()['id']
    class_id = client.post('/classes/', json={
        'subject_id': subject_id,
        'teacher_id': teacher_id,
        'semester': '2027/1'
    }).json()['id']

    return {
        'subject_id': subject_id,
        'teacher_id': teacher_id,
        'student_id': student_id,
        'class_id': class_id
    }