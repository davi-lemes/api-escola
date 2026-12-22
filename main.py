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

# Rotas de Subjects
@app.post(
    '/subjects/',
    response_model=schemas.SubjectResponse,
    status_code=201
)
def create_subject(
    subject: schemas.SubjectCreate,
    db: Session = Depends(get_db)
):
    if not db.get(models.Teacher, subject.teacher_id):
        raise HTTPException(status_code=404, detail='Professor não encontrado')
    
    db_subject = models.Subject(**subject.model_dump())
    db.add(db_subject)
    db.commit()
    db.refresh(db_subject)
    return db_subject

@app.get(
    '/subjects/',
    response_model=List[schemas.SubjectResponse]
)
def list_subjects(db: Session = Depends(get_db)):
    return (
        db.query(models.Subject)
        .options(joinedload(models.Subject.teacher))
        .all()
    )

# Rotas de Student
@app.post(
    '/students/',
    response_model=schemas.StudentResponse,
    status_code=201
)
def create_student(
    student: schemas.StudentCreate,
    db: Session = Depends(get_db)
):
    existing_email = (
        db.query(models.Student)
        .filter(models.Student.email == student.email)
        .first()
    )

    if existing_email:
        raise HTTPException(status_code=409, detail='Email já cadastrado') # 409 indica um conflito com registro existente
    
    db_student = models.Student(**student.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

@app.get(
    '/students/',
    response_model=List[schemas.StudentResponse]
)
def list_students(db: Session = Depends(get_db)):
    return (db.query(models.Student)
            .options(joinedload(models.Student.profile))
            .all()
    )