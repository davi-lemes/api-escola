from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import get_db
from utils import get_or_404

router = APIRouter(prefix='/enrollments', tags=['Enrollments'])

@router.post(
    '/',
    response_model=schemas.EnrollmentResponse,
    status_code=201
)
def create_enrollment(
    enrollment: schemas.EnrollmentCreate,
    db: Session = Depends(get_db)
):

    get_or_404(db, models.Student, enrollment.student_id, 'Aluno não encontrado')

    school_class = get_or_404(db, models.SchoolClass, enrollment.class_id, 'Turma não encontrada')
    
    existing_enrollments = (
        db.query(models.Enrollment)
        .filter(models.Enrollment.student_id == enrollment.student_id,
                models.Enrollment.class_id == enrollment.class_id
        )
        .first()
    )

    if existing_enrollments:
        raise HTTPException(status_code=409, detail='Aluno já matriculado nesta turma')

    same_subject = (
        db.query(models.Enrollment)
        .join(models.SchoolClass)
        .filter(
            models.Enrollment.student_id == enrollment.student_id,
            models.SchoolClass.subject_id == school_class.subject_id,
            models.SchoolClass.semester == school_class.semester
        )
        .first()
    )

    if same_subject:
        raise HTTPException(status_code=409, detail='Aluno já cursa essa matéria nesse semestre')

    db_enrollment = models.Enrollment(**enrollment.model_dump())
    db.add(db_enrollment)
    db.commit()
    db.refresh(db_enrollment)
    return db_enrollment

@router.get(
    '/',
    response_model=List[schemas.EnrollmentResponse]
)
def list_enrollments(db: Session = Depends(get_db)):
    return db.query(models.Enrollment).all()

@router.get(
    '/{enrollment_id}',
    response_model=schemas.EnrollmentResponse
)
def get_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db)
):
    return get_or_404(db, models.Enrollment, enrollment_id, 'Matrícula não encontrada')

@router.delete(
    '/{enrollment_id}',
    status_code=204
)
def delete_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db)
):
    db_enrollment = get_or_404(db, models.Enrollment, enrollment_id, 'Matrícula não encontrada')

    db.delete(db_enrollment)
    db.commit()