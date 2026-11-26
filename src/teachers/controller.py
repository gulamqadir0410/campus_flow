from fastapi import HTTPException
from sqlalchemy.orm import Session

from src.academics.models import ClassTeacherAssignment, TeachingAssignment
from src.teachers.models import Teacher
from src.teachers.schemas import TeacherCreate, TeacherUpdate, TeacherStatusUpdate


def create_teacher(body: TeacherCreate, db: Session):
    existing_teacher = db.query(Teacher).filter(
        Teacher.employee_number == body.employee_number
    ).first()

    if existing_teacher:
        raise HTTPException(409, detail=f"Teacher with employee number {body.employee_number} already exists")

    existing_email = db.query(Teacher).filter(
        Teacher.email == body.email
    ).first()

    if existing_email:
        raise HTTPException(409, detail=f"Teacher with email {body.email} already exists")

    new_teacher = Teacher(**body.model_dump())

    db.add(new_teacher)
    db.commit()
    db.refresh(new_teacher)

    return new_teacher


def get_all_teachers(page: int, limit: int, db: Session):
    offset = (page - 1) * limit

    total_teachers = db.query(Teacher).count()

    teachers = db.query(Teacher).order_by(Teacher.id).offset(offset).limit(limit).all()

    total_pages = (total_teachers + limit - 1) // limit

    return {
        "page": page,
        "limit": limit,
        "total_teachers": total_teachers,
        "total_pages": total_pages,
        "teachers": teachers
    }


def get_teachers_by_id(teacher_id: int, db: Session):
    teacher_details = db.query(Teacher).filter(
        Teacher.id == teacher_id
    ).first()

    if not teacher_details:
        raise HTTPException(404, detail=f"Teacher with ID {teacher_id} not found")

    return teacher_details


def get_teachers_by_employee_num(employee_number: str, db: Session):
    teacher_details = db.query(Teacher).filter(
        Teacher.employee_number == employee_number
    ).first()

    if not teacher_details:
        raise HTTPException(404, detail=f"Teacher with employee number {employee_number} not found")

    return teacher_details

def update_teacher(teacher_id:int,body:TeacherUpdate,db:Session):

    existing_teacher = db.query(Teacher).filter(
        Teacher.id == teacher_id
    ).first()

    if not existing_teacher:
        raise HTTPException(404, detail=f"Teacher with ID {teacher_id} not found")


    updated_data = body.model_dump(exclude_unset=True)


    for field in ["first_name", "last_name", "email", "employment_status"]:
        if field in updated_data and updated_data[field] is None:
            raise HTTPException(422, detail=f"{field} cannot be null")

    if "email" in updated_data:
        existing_email = db.query(Teacher).filter(
            Teacher.email == updated_data["email"],
            Teacher.id != teacher_id
        ).first()

        if existing_email:
            raise HTTPException(409,detail=f"Teacher with email '{updated_data['email']}' already exists")

    for key,val in updated_data.items():
        setattr(existing_teacher,key,val)

    db.add(existing_teacher)
    db.commit()
    db.refresh(existing_teacher)

    return existing_teacher

def update_teacher_status(teacher_id:int,body:TeacherStatusUpdate,db:Session):

    existing_teacher = db.query(Teacher).filter(
        Teacher.id == teacher_id
    ).first()

    if not existing_teacher:
        raise HTTPException(404,detail=f"Teacher with ID {teacher_id} not found")

    existing_teacher.employment_status = body.employment_status

    db.commit()
    db.refresh(existing_teacher)

    return {
        "message":"Teacher status updated successfully", "teacher": existing_teacher
    }

def delete_teacher(teacher_id:int, db:Session):

    existing_teacher = db.query(Teacher).filter(
        Teacher.id == teacher_id
    ).first()

    if not existing_teacher:
        raise HTTPException(404, detail=f"Teacher with ID {teacher_id} not found")

    existing_teacher_assignment = db.query(ClassTeacherAssignment).filter(
        ClassTeacherAssignment.teacher_id == teacher_id
    ).first()

    if existing_teacher_assignment:
        raise HTTPException(409,detail="Cannot delete teacher because class teacher assignment history exists")

    existing_subject_teaching_assignment =db.query(TeachingAssignment).filter(
        TeachingAssignment.teacher_id == teacher_id
    ).first()

    if existing_subject_teaching_assignment:
        raise HTTPException(409, detail="Cannot delete teacher because teaching assignment history exists.")


    db.delete(existing_teacher)
    db.commit()

    return None

