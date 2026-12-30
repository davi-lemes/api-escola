from typing import Optional, Annotated
from pydantic import (BaseModel, ConfigDict, EmailStr, AfterValidator,
                      Field, PastDate, StringConstraints)

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

Email = Annotated[EmailStr, AfterValidator(str.lower)]

# Schemas de Profile
class ProfileBase(BaseModel):
    birthdate: PastDate
    address: Optional[str] = None
    student_id: int

class ProfileCreate(ProfileBase):
    pass

class ProfileResponse(ProfileBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# Schemas de Teacher
class TeacherBase(BaseModel):
    name: Name

class TeacherCreate(TeacherBase):
    pass

class TeacherResponse(TeacherBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# Schemas de Subject
class SubjectBase(BaseModel):
    name: Name
    workload: Optional[int] = Field(default=None, gt=0, le=1000)

class SubjectCreate(SubjectBase):
    pass

class SubjectResponse(SubjectBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# Schemas de Student
class StudentBase(BaseModel):
    name: Name
    email: Email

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
    semester: str = Field(pattern=r'^\d{4}/[12]$')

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