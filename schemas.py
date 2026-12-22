from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from datetime import date

class TeacherBase(BaseModel):
    name: str

class TeacherCreate(TeacherBase):
    pass

class TeacherResponse(TeacherBase):
    id: int
    model_config = ConfigDict(from_attributes=True)