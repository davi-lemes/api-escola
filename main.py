from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
import models, schemas
from database import engine, get_db
from typing import List
from routers import teachers, subjects, students


models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(teachers.router)
app.include_router(subjects.router)
app.include_router(students.router)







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

@app.get(
    '/profiles/{profile_id}',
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

@app.put(
    '/profiles/{profile_id}',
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

@app.delete(
    '/profiles/{profile_id}',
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

# Rotas de SchoolClass
@app.post(
    '/classes/',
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

@app.get(
    '/classes/',
    response_model=List[schemas.SchoolClassResponse]
)
def list_school_classes(db: Session = Depends(get_db)):
    return (db.query(models.SchoolClass)
            .options(joinedload(models.SchoolClass.subject),
            joinedload(models.SchoolClass.teacher))
            .all()
    )

@app.get(
    '/classes/{school_class_id}',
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
    
@app.put(
    '/classes/{school_class_id}',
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

@app.delete(
    '/classes/{school_class_id}',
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