from fastapi import APIRouter,Depends,status,Query
from sqlalchemy.orm import Session
from src.teachers.schemas import TeacherCreate,TeacherResponse, TeacherUpdate, TeacherStatusUpdate
from src.teachers import controller
from src.utils.db import get_db

teachers_routes = APIRouter(prefix="/teachers")

@teachers_routes.post("",response_model=TeacherResponse,status_code=status.HTTP_201_CREATED)
def create_teacher(body:TeacherCreate,db:Session = Depends(get_db)):
    return controller.create_teacher(body,db)

@teachers_routes.get("",status_code=status.HTTP_200_OK)
def get_all_teachers( page: int = Query(1, ge=1),
                      limit: int = Query(10, ge=1, le=100),
                      db:Session = Depends(get_db)):

    return controller.get_all_teachers(page, limit, db)

@teachers_routes.get("/by-employee-number/{employee_number}",response_model=TeacherResponse,status_code=status.HTTP_200_OK)
def get_teachers_by_employee_num(employee_number: str, db: Session = Depends(get_db)):
    return controller.get_teachers_by_employee_num(employee_number, db)

@teachers_routes.get("/{teacher_id}",response_model=TeacherResponse,status_code=status.HTTP_200_OK)
def get_teachers_by_id(teacher_id:int,db:Session = Depends(get_db)):
    return controller.get_teachers_by_id(teacher_id, db)

@teachers_routes.patch("/{teacher_id}", response_model=TeacherResponse, status_code=status.HTTP_200_OK)
def update_teacher(teacher_id: int, body: TeacherUpdate, db: Session = Depends(get_db)):
    return controller.update_teacher(teacher_id, body, db)

@teachers_routes.patch("/{teacher_id}/status", status_code=status.HTTP_200_OK)
def update_teacher_status(teacher_id: int, body: TeacherStatusUpdate, db: Session = Depends(get_db)):
    return controller.update_teacher_status(teacher_id, body, db)

@teachers_routes.delete("/{teacher_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_teacher(teacher_id: int, db: Session = Depends(get_db)):
    return controller.delete_teacher(teacher_id, db)