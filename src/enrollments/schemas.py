from datetime import date

from pydantic import BaseModel, ConfigDict


class EnrollmentCreate(BaseModel):
    student_id: int
    school_class_id: int
    roll_number: int | None = None

class EnrollmentResponse(BaseModel):
    id: int
    student_id: int
    school_class_id: int
    roll_number: str | None
    enrolled_at: date
    left_at: date | None
    status: str
    model_config = ConfigDict(from_attributes=True)

class EnrollmentTransfer(BaseModel):
    new_school_class_id: int
    new_roll_number: int | None = None


class EnrollmentLeave(BaseModel):
    status:str
    left_at:date | None = None

