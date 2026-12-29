from fastapi import FastAPI
import models
from database import engine
from routers import teachers, subjects, students, profiles, school_classes, enrollments


models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(teachers.router)
app.include_router(subjects.router)
app.include_router(students.router)
app.include_router(profiles.router)
app.include_router(school_classes.router)
app.include_router(enrollments.router)