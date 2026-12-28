from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
import models, schemas
from database import get_db

router = APIRouter(prefix='/subjects', tags=['Subject'])

@router.post(
    '/',
    response_model=schemas.SubjectResponse,
    status_code=201
)
def create_subject(
    subject: schemas.SubjectCreate,
    db: Session = Depends(get_db)
):
    existing_subject = (
        db.query(models.Subject)
        .filter(func.lower(models.Subject.name) == subject.name.lower())
        .first()
    )

    if existing_subject:
        raise HTTPException(status_code=409, detail='Matéria já cadastrada')

    db_subject = models.Subject(**subject.model_dump())
    db.add(db_subject)
    db.commit()
    db.refresh(db_subject)
    return db_subject

@router.get(
    '/',
    response_model=List[schemas.SubjectResponse]
)
def list_subjects(db: Session = Depends(get_db)):
    return (db.query(models.Subject).all())

@router.get(
    '/{subject_id}',
    response_model=schemas.SubjectResponse
)
def get_subject(
    subject_id: int,
    db: Session = Depends(get_db)
):
    db_subject = db.get(models.Subject, subject_id)
    if not db_subject:
        raise HTTPException(status_code=404, detail='Matéria não encontrada')
    return db_subject

@router.put(
    '/{subject_id}',
    response_model=schemas.SubjectResponse
)
def update_subject(
    subject_id: int,
    subject: schemas.SubjectCreate,
    db: Session = Depends(get_db)
):
    db_subject = db.get(models.Subject, subject_id)
    if not db_subject:
        raise HTTPException(status_code=404, detail='Matéria não encontrada')

    existing_subjects = (db.query(
        models.Subject)
        .filter(func.lower(models.Subject.name) == subject.name.lower(),
        models.Subject.id != subject_id
    ).first()
)
    if existing_subjects:
        raise HTTPException(status_code=409, detail='Matéria já cadastrada')
    
    for field, value in subject.model_dump().items():
        setattr(db_subject, field, value)

    db.commit()
    db.refresh(db_subject)
    return db_subject

@router.delete(
    '/{subject_id}',
    status_code=204
)
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db)
):
    db_subject = db.get(models.Subject, subject_id)
    if not db_subject:
        raise HTTPException(status_code=404, detail='Matéria não encontrada')

    if db_subject.school_classes:
        raise HTTPException(status_code=409, detail='Matéria possui turmas cadastradas')

    db.delete(db_subject)
    db.commit()
