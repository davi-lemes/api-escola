from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import get_db

router = APIRouter(prefix='/profiles', tags=['Profiles'])

@router.post(
    '/',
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

@router.get(
    '/',
    response_model=List[schemas.ProfileResponse]
)
def list_profiles(db: Session = Depends(get_db)):
    return db.query(models.Profile).all()

@router.get(
    '/{profile_id}',
    response_model=schemas.ProfileResponse
)
def get_profile(
    profile_id: int,
    db: Session = Depends(get_db)
):
    db_profile = db.get(models.Profile, profile_id)
    if not db_profile:
        raise HTTPException(status_code=404, detail='Perfil não encontrado')
    return db_profile

@router.put(
    '/{profile_id}',
    response_model=schemas.ProfileResponse
)
def update_profile(
    profile_id: int,
    profile: schemas.ProfileCreate,
    db: Session = Depends(get_db)
):
    db_profile = db.get(models.Profile, profile_id)
    if not db_profile:
        raise HTTPException(status_code=404, detail='Perfil não encontrado')

    if not db.get(models.Student, profile.student_id):
        raise HTTPException(status_code=404, detail='Aluno não encontrado')

    existing_profile = (
            db.query(models.Profile)
            .filter(models.Profile.student_id == profile.student_id, models.Profile.id != profile_id)
            .first()
        )
    if existing_profile:
        raise HTTPException(status_code=409, detail='Perfil de aluno já existente')

    for field, value in profile.model_dump().items():
        setattr(db_profile, field, value)

    db.commit()
    db.refresh(db_profile)
    return db_profile

@router.delete(
    '/{profile_id}',
    status_code=204
)
def delete_profile(
    profile_id: int,
    db: Session = Depends(get_db)
):
    db_profile = db.get(models.Profile, profile_id)
    if not db_profile:
        raise HTTPException(status_code=404, detail='Perfil não encontrado')

    db.delete(db_profile)
    db.commit()