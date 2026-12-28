from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
import models, schemas
from database import engine, SessionLocal
from typing import List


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

@app.get(
    '/teachers/{teacher_id}',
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

@app.put(
        '/teachers/{teacher_id}',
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

@app.delete(
    '/teachers/{teacher_id}',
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

@app.get(
    '/subjects/',
    response_model=List[schemas.SubjectResponse]
)
def list_subjects(db: Session = Depends(get_db)):
    return (db.query(models.Subject).all())

@app.get(
    '/subjects/{subject_id}',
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

@app.put(
    '/subjects/{subject_id}',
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

@app.delete(
    '/subjects/{subject_id}',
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

@app.get(
    '/students/{student_id}',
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

@app.put(
    '/students/{student_id}',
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

@app.delete(
    '/students/{student_id}',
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