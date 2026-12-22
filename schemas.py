from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from datetime import date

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
    teacher_id: int

class SubjectCreate(SubjectBase):
    pass

class SubjectResponse(SubjectBase):
    id: int
    teacher: TeacherResponse
    model_config = ConfigDict(from_attributes=True)