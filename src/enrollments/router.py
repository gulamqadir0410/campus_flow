from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from src.enrollments import controller
from src.enrollments.schemas import EnrollmentCreate, EnrollmentResponse, EnrollmentTransfer, EnrollmentLeave
from src.utils.db import get_db

enrollments_routes = APIRouter(prefix="/enrollments", tags=["Enrollments"])


# CREATE ENROLLMENT
@enrollments_routes.post("", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
def create_enrollment(body: EnrollmentCreate, db: Session = Depends(get_db)):
    return controller.create_enrollment(body, db)


# GET ALL ENROLLMENTS (WITH OPTIONAL FILTERS)
@enrollments_routes.get("", response_model=list[EnrollmentResponse], status_code=status.HTTP_200_OK)
def get_all_enrollments(
    school_class_id: int | None = Query(None),
    student_status: str | None = Query(None),
    db: Session = Depends(get_db)
):
    return controller.get_all_enrollments(school_class_id, student_status, db)


# GET STUDENT'S FULL ENROLLMENT HISTORY
@enrollments_routes.get("/student/{student_id}", response_model=list[EnrollmentResponse], status_code=status.HTTP_200_OK)
def get_student_enrollments(student_id: int, db: Session = Depends(get_db)):
    return controller.get_student_enrollments(student_id, db)


# GET ENROLLMENT BY ID
@enrollments_routes.get("/{enrollment_id}", response_model=EnrollmentResponse, status_code=status.HTTP_200_OK)
def get_enrollment_by_id(enrollment_id: int, db: Session = Depends(get_db)):
    return controller.get_enrollment_by_id(enrollment_id, db)


# TRANSFER STUDENT
@enrollments_routes.patch("/{enrollment_id}/transfer", response_model=EnrollmentResponse, status_code=status.HTTP_200_OK)
def transfer_student(enrollment_id: int, body: EnrollmentTransfer, db: Session = Depends(get_db)):
    return controller.transfer_student(enrollment_id, body, db)

# ENROLLMENT LEAVE
@enrollments_routes.patch("/{enrollment_id}/leave",status_code=status.HTTP_200_OK)
def leave_enrollment(enrollment_id:int,body:EnrollmentLeave,db:Session = Depends(get_db)):
    return controller.leave_enrollment(enrollment_id, body, db)

