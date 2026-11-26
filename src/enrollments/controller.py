from datetime import date
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Integer
from src.students.models import Student, StudentEnrollment
from src.academics.models import SchoolClass
from src.enrollments.schemas import EnrollmentCreate, EnrollmentTransfer, EnrollmentLeave


def create_enrollment(body: EnrollmentCreate, db: Session):

    # 1. Check whether the student exists
    existing_student = db.get(Student, body.student_id)

    if not existing_student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student ID {body.student_id} does not exist"
        )

    # 2. Check whether the class exists
    existing_class = db.get(SchoolClass, body.school_class_id)

    if not existing_class:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Class ID {body.school_class_id} does not exist"
        )

    # 3. Check whether the student already has an active enrollment
    existing_enrollment = db.query(StudentEnrollment).filter(
        StudentEnrollment.student_id == body.student_id,
        StudentEnrollment.status == "active"
    ).first()

    if existing_enrollment:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Student already has an active enrollment"
        )

    # 4. Check manual roll-number availability
    if body.roll_number is not None:

        existing_roll = db.query(StudentEnrollment).filter(
            StudentEnrollment.school_class_id == body.school_class_id,
            StudentEnrollment.roll_number == str(body.roll_number),
            StudentEnrollment.status == "active"
        ).first()

        if existing_roll:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Roll number already assigned in this class"
            )

        assigned_roll_number = str(body.roll_number)

    else:
        # 5. Automatically find the highest active roll number
        highest_roll = db.query(
            func.max(cast(StudentEnrollment.roll_number, Integer))
        ).filter(
            StudentEnrollment.school_class_id == body.school_class_id,
            StudentEnrollment.status == "active"
        ).scalar()
        assigned_roll_number = str((highest_roll or 0) + 1)

    # 6. Prepare enrollment data
    enrollment_data = body.model_dump(exclude_unset=True)

    # Override roll_number with the manually selected or generated number
    enrollment_data["roll_number"] = assigned_roll_number

    # 7. Create enrollment object
    new_enrollment = StudentEnrollment(**enrollment_data)

    try:
        db.add(new_enrollment)
        db.commit()
        db.refresh(new_enrollment)

        return new_enrollment

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Enrollment creation failed"
        )


def get_all_enrollments(school_class_id: int | None, student_status: str | None, db: Session):

    query = db.query(StudentEnrollment)

    if school_class_id is not None:
        query = query.filter(StudentEnrollment.school_class_id == school_class_id)

    if student_status is not None:
        query = query.filter(StudentEnrollment.status == student_status)

    return query.all()


def get_enrollment_by_id(enrollment_id: int, db: Session):

    existing_enrollment = db.get(StudentEnrollment, enrollment_id)

    if not existing_enrollment:
        raise HTTPException(404, detail=f"Enrollment with ID {enrollment_id} not found")

    return existing_enrollment


def get_student_enrollments(student_id: int, db: Session):

    student = db.get(Student, student_id)
    if not student:
        raise HTTPException(404, detail=f"Student with ID {student_id} not found")

    student_enrollments = db.query(StudentEnrollment).filter(
        StudentEnrollment.student_id == student_id
    ).order_by(StudentEnrollment.enrolled_at.desc()).all()

    return student_enrollments


def transfer_student(enrollment_id: int, body: EnrollmentTransfer, db: Session):

    # 1. Verify existing enrollment
    existing_enrollment = db.get(StudentEnrollment, enrollment_id)

    if not existing_enrollment:
        raise HTTPException(404, detail=f"Student enrollment with ID {enrollment_id} not found")

    # 2. Check enrollment is active
    if existing_enrollment.status != "active":
        raise HTTPException(400, detail="Cannot transfer an inactive or closed enrollment")

    # 3. Verify destination class exists
    existing_school_class = db.get(SchoolClass, body.new_school_class_id)

    if not existing_school_class:
        raise HTTPException(404, detail=f"Class ID {body.new_school_class_id} does not exist")

    # 4. Check if trying to transfer to the exact same class
    if existing_enrollment.school_class_id == body.new_school_class_id:
        raise HTTPException(400, detail="Student is already enrolled in this class")

    # 5. Determine roll number in the destination class
    if body.new_roll_number is not None:
        existing_roll = db.query(StudentEnrollment).filter(
            StudentEnrollment.school_class_id == body.new_school_class_id,
            StudentEnrollment.roll_number == str(body.new_roll_number),
            StudentEnrollment.status == "active"
        ).first()

        if existing_roll:
            raise HTTPException(409, detail="Roll number already assigned in destination class")

        assigned_roll_number = str(body.new_roll_number)
    else:
        highest_roll = db.query(
            func.max(cast(StudentEnrollment.roll_number, Integer))
        ).filter(
            StudentEnrollment.school_class_id == body.new_school_class_id,
            StudentEnrollment.status == "active"
        ).scalar()
        assigned_roll_number = str((highest_roll or 0) + 1)

    # 6. Close the old enrollment
    existing_enrollment.status = "transferred"
    existing_enrollment.left_at = date.today()

    # 7. Create the new enrollment
    new_enrollment = StudentEnrollment(
        student_id=existing_enrollment.student_id,
        school_class_id=body.new_school_class_id,
        roll_number=assigned_roll_number,
        enrolled_at=date.today(),
        status="active"
    )

    try:
        db.add(new_enrollment)
        db.commit()
        db.refresh(new_enrollment)

        return new_enrollment
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Student transfer failed"
        )

def leave_enrollment(enrollment_id:int,body:EnrollmentLeave,db:Session):

    existing_enrollment = db.get(StudentEnrollment,enrollment_id)

    if not existing_enrollment:
        raise HTTPException(404, detail=f"Enrollment with ID {enrollment_id} not found")

    if existing_enrollment.status != "active":
        raise HTTPException(400, detail="Cannot close an enrollment that is not active")

    existing_enrollment.status = body.status
    existing_enrollment.left_at = body.left_at or date.today()

    try:
        db.add(existing_enrollment)
        db.commit()
        db.refresh(existing_enrollment)
        return existing_enrollment
    except Exception:
        db.rollback()
        raise HTTPException(500,detail="Failed to close enrollment")
