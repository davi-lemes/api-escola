from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
import models, schemas
from database import get_db

router = APIRouter(prefix='/classes', tags=['Classes'])

@router.post(
    '/',
    response_model=schemas.SchoolClassResponse,
    status_code=201
)
def create_school_class(
    school_class: schemas.SchoolClassCreate,
    db: Session = Depends(get_db)
):

    if not db.get(models.Subject, school_class.subject_id):
        raise HTTPException(status_code=404, detail='Matéria não encontrada')

    if not db.get(models.Teacher, school_class.teacher_id):
        raise HTTPException(status_code=404, detail='Professor não encontrado')
    
    existing_class = (
        db.query(models.SchoolClass)
        .filter(
            models.SchoolClass.subject_id == school_class.subject_id,
            models.SchoolClass.teacher_id == school_class.teacher_id,
            models.SchoolClass.semester == school_class.semester
        )
        .first()
    )

    if existing_class:
        raise HTTPException(status_code=409, detail='Turma já cadastrada')

    db_school_class = models.SchoolClass(**school_class.model_dump())
    db.add(db_school_class)
    db.commit()
    db.refresh(db_school_class)
    return db_school_class

@router.get(
    '/',
    response_model=List[schemas.SchoolClassResponse]
)
def list_school_classes(db: Session = Depends(get_db)):
    return (db.query(models.SchoolClass)
            .options(joinedload(models.SchoolClass.subject),
            joinedload(models.SchoolClass.teacher))
            .all()
    )

@router.get(
    '/{school_class_id}',
    response_model=schemas.SchoolClassResponse
)
def get_school_class(
    school_class_id: int,
    db: Session = Depends(get_db)
):
    db_school_class = db.get(models.SchoolClass, school_class_id)
    if not db_school_class:
        raise HTTPException(status_code=404, detail='Turma não encontrada')
    return db_school_class
    
@router.put(
    '/{school_class_id}',
    response_model=schemas.SchoolClassResponse
)
def update_school_class(
    school_class_id: int,
    school_class: schemas.SchoolClassCreate,
    db: Session = Depends(get_db)
):
    db_school_class = db.get(models.SchoolClass, school_class_id)
    if not db_school_class:
        raise HTTPException(status_code=404, detail='Turma não encontrada')

    if not db.get(models.Subject, school_class.subject_id):
        raise HTTPException(status_code=404, detail='Matéria não encontrada')

    if not db.get(models.Teacher, school_class.teacher_id):
        raise HTTPException(status_code=404, detail='Professor não encontrado')

    existing_class = (
            db.query(models.SchoolClass)
            .filter(
                models.SchoolClass.subject_id == school_class.subject_id,
                models.SchoolClass.teacher_id == school_class.teacher_id,
                models.SchoolClass.semester == school_class.semester,
                models.SchoolClass.id != school_class_id
            )
            .first()
        )
    
    if existing_class:
        raise HTTPException(status_code=409, detail='Turma já cadastrada')

    changes_subject_or_semester = (
        db_school_class.subject_id != school_class.subject_id
        or db_school_class.semester != school_class.semester
    )

    if db_school_class.enrollments and changes_subject_or_semester:
        raise HTTPException(status_code=409, detail='Turma com matrículas: só é permitido trocar o professor')

    for field, value in school_class.model_dump().items():
        setattr(db_school_class, field, value)

    db.commit()
    db.refresh(db_school_class)
    return db_school_class

@router.delete(
    '/{school_class_id}',
    status_code=204
)
def delete_school_class(
    school_class_id: int,
    db: Session = Depends(get_db)
):
    db_school_class = db.get(models.SchoolClass, school_class_id)
    if not db_school_class:
        raise HTTPException(status_code=404, detail='Turma não encontrada')

    if db_school_class.enrollments:
        raise HTTPException(status_code=409, detail='Turma possui matrículas cadastradas')

    db.delete(db_school_class)
    db.commit()
