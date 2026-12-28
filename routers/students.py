from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
import models, schemas
from database import get_db

router = APIRouter(prefix='/students', tags=['Students'])

@router.post(
    '/',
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

@router.get(
    '/',
    response_model=List[schemas.StudentResponse]
)
def list_students(db: Session = Depends(get_db)):
    return (db.query(models.Student)
            .options(joinedload(models.Student.profile))
            .all()
    )

@router.get(
    '/{student_id}',
    response_model=schemas.StudentResponse
)
def get_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    db_student = db.get(models.Student, student_id)
    if not db_student:
        raise HTTPException(status_code=404, detail='Aluno não encontrado')
    return db_student

@router.put(
    '/{student_id}',
    response_model=schemas.StudentResponse
)
def update_student(
    student_id: int,
    student: schemas.StudentCreate,
    db: Session = Depends(get_db)
):
    db_student = db.get(models.Student, student_id)
    if not db_student:
        raise HTTPException(status_code=404, detail='Aluno não encontrado')

    existing_email = (
            db.query(models.Student)
            .filter(models.Student.email == student.email, models.Student.id != student_id)
            .first()
        )
    
    if existing_email:
        raise HTTPException(status_code=409, detail='Email já cadastrado')

    for field, value in student.model_dump().items():
        setattr(db_student, field, value)

    db.commit()
    db.refresh(db_student)
    return db_student

@router.delete(
    '/{student_id}',
    status_code=204
)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    db_student = db.get(models.Student, student_id)
    if not db_student:
        raise HTTPException(status_code=404, detail='Aluno não encontrado')

    if db_student.enrollments:
        raise HTTPException(status_code=409, detail='Aluno possui matrículas cadastradas')

    db.delete(db_student)
    db.commit()