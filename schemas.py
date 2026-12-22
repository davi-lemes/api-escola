from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import date

# Schemas de Profile
class ProfileBase(BaseModel):
    birthdate: date
    address: Optional[str] = None
    student_id: int

class ProfileCreate(ProfileBase):
    pass

class ProfileResponse(ProfileBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# Schemas de Teacher
class TeacherBase(BaseModel):
    name: str

class TeacherCreate(TeacherBase):
    pass

class TeacherResponse(TeacherBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# Schemas de Subject
class SubjectBase(BaseModel):
    name: str
    workload: Optional[int] = None

class SubjectCreate(SubjectBase):
    pass

class SubjectResponse(SubjectBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# Schemas de Student
class StudentBase(BaseModel):
    name: str
    email: EmailStr

class StudentCreate(StudentBase):
    pass

class StudentResponse(StudentBase):
    id:int
    profile: Optional[ProfileResponse] = None
    model_config = ConfigDict(from_attributes=True)

# Schemas de SchoolClass
class SchoolClassBase(BaseModel):
    subject_id: int
    teacher_id: int
    semester: str

class SchoolClassCreate(SchoolClassBase):
    pass

class SchoolClassResponse(SchoolClassBase):
    id: int
    subject: SubjectResponse
    teacher: TeacherResponse
    model_config = ConfigDict(from_attributes=True)

# Schemas de Enrollment
class EnrollmentBase(BaseModel):
    student_id: int
    class_id: int

class EnrollmentCreate(EnrollmentBase):
    pass

class EnrollmentResponse(EnrollmentBase):
    id: int
    model_config = ConfigDict(from_attributes=True)