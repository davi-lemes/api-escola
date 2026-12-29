from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import engine, get_db
from typing import List
from routers import teachers, subjects, students, profiles, school_classes


models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(teachers.router)
app.include_router(subjects.router)
app.include_router(students.router)
app.include_router(profiles.router)
app.include_router(school_classes.router)


# Rotas de enrollment
@app.post(
    '/enrollments/',
    response_model=schemas.EnrollmentResponse,
    status_code=201
)
def create_enrollment(
    enrollment: schemas.EnrollmentCreate,
    db: Session = Depends(get_db)
):

    if not db.get(models.Student, enrollment.student_id):
        raise HTTPException(status_code=404, detail='Aluno não encontrado')

    school_class = db.get(models.SchoolClass, enrollment.class_id)
    if not school_class:
        raise HTTPException(status_code=404, detail='Turma não encontrada')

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

@app.get(
    '/enrollments/',
    response_model=List[schemas.EnrollmentResponse]
)
def list_enrollments(db: Session = Depends(get_db)):
    return db.query(models.Enrollment).all()

@app.get(
    '/enrollments/{enrollment_id}',
    response_model=schemas.EnrollmentResponse
)
def get_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db)
):
    db_enrollment = db.get(models.Enrollment, enrollment_id)
    if not db_enrollment:
        raise HTTPException(status_code=404, detail='Matrícula não encontrada')
    return db_enrollment

@app.delete(
    '/enrollments/{enrollment_id}',
    status_code=204
)
def delete_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db)
):
    db_enrollment = db.get(models.Enrollment, enrollment_id)
    if not db_enrollment:
        raise HTTPException(status_code=404, detail='Matrícula não encontrada')

    db.delete(db_enrollment)
    db.commit()