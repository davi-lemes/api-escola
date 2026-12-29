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