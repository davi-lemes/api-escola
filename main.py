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
    existing_subject = (
        db.query(models.Subject)
        .filter(models.Subject.name == subject.name)
        .first()
    )

    if existing_subject:
        raise HTTPException (status_code=409, detail='Matéria já cadastrada')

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
        db.query(models.Subject).all())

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

# Rotas de Profile
@app.post(
    '/profiles/',
    response_model=schemas.ProfileResponse,
    status_code=201
)
def create_profile(
    profile: schemas.ProfileCreate,
    db: Session = Depends(get_db)
):
    if not db.get(models.Student, profile.student_id):
        raise HTTPException(status_code=404, detail='Aluno não encontrado')

    existing_profile = (
        db.query(models.Profile)
        .filter(models.Profile.student_id == profile.student_id)
        .first()
    )
    if existing_profile:
        raise HTTPException(status_code=409, detail='Perfil de aluno já existente')

    db_profile = models.Profile(**profile.model_dump())
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return db_profile

@app.get(
    '/profiles/',
    response_model=List[schemas.ProfileResponse]
)
def list_profiles(db: Session = Depends(get_db)):
    return db.query(models.Profile).all()