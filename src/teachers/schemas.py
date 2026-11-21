from datetime import date, datetime
from pydantic import BaseModel, EmailStr, ConfigDict


class TeacherCreate(BaseModel):

    employee_number: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: str | None = None
    hire_date: date | None = None
    employment_status: str = "active"

class TeacherUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    hire_date: date | None = None
    employment_status: str | None = None

class TeacherResponse(BaseModel):
    id:int
    employee_number: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: str | None
    hire_date: date | None
    employment_status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TeacherStatusUpdate(BaseModel):
    employment_status: str