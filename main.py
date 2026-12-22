from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import engine, SessionLocal
from typing import List
from sqlalchemy.orm import joinedload

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Rotas de Teacher
@app.post(
    '/teachers/',
    response_model=schemas.TeacherResponse,
    status_code=201 # status code que indica um registro criado
)
def create_teacher(
    teacher: schemas.TeacherCreate,
    db: Session = Depends(get_db)
):
    db_teacher = models.Teacher(**teacher.model_dump())
    db.add(db_teacher)
    db.commit()
    db.refresh(db_teacher)
    return db_teacher

@app.get(
    '/teachers/',
    response_model=List[schemas.TeacherResponse]
)
def list_teachers(db: Session = Depends(get_db)):
    return db.query(models.Teacher).all()