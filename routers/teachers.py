from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import get_db

router = APIRouter(prefix='/teachers', tags=['Teachers'])

@router.post(
    '/',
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

@router.get(
    '/',
    response_model=List[schemas.TeacherResponse]
)
def list_teachers(db: Session = Depends(get_db)):
    return db.query(models.Teacher).all()

@router.get(
    '/{teacher_id}',
    response_model=schemas.TeacherResponse
)
def get_teacher(
    teacher_id: int,
    db: Session = Depends(get_db)
):
    db_teacher = db.get(models.Teacher, teacher_id)
    if not db_teacher:
        raise HTTPException(status_code=404, detail='Professor não encontrado')
    return db_teacher

@router.put(
        '/{teacher_id}',
        response_model=schemas.TeacherResponse
)
def update_teacher(
    teacher_id: int,
    teacher: schemas.TeacherCreate,
    db: Session = Depends(get_db)
):
    db_teacher = db.get(models.Teacher, teacher_id)
    if not db_teacher:
        raise HTTPException(status_code=404, detail='Professor não encontrado')

    for field, value in teacher.model_dump().items():
        setattr(db_teacher, field, value)

    db.commit()
    db.refresh(db_teacher)
    return db_teacher

@router.delete(
    '/{teacher_id}',
    status_code=204
)
def delete_teacher(
    teacher_id: int,
    db: Session = Depends(get_db)
):
    db_teacher = db.get(models.Teacher, teacher_id)
    if not db_teacher:
        raise HTTPException(status_code=404, detail='Professor não encontrado')

    if db_teacher.school_classes:
        raise HTTPException(status_code=409, detail='Professor possui turmas cadastradas')

    db.delete(db_teacher)
    db.commit()