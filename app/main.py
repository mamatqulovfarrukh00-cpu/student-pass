from pathlib import Path


from fastapi import FastAPI, Request, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from app.database import engine,Base
from sqlalchemy.orm import Session
from fastapi import Depends
from app.database import SessionLocal
from fastapi import UploadFile,File
from app import models
from dotenv import load_dotenv
import shutil
import uuid
from starlette.middleware.sessions import SessionMiddleware
import os

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")


# PROJECT SETTINGS

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Student Pass System",
    description="Система пропусков общежития",
    version="1.0.0"
    
)
Base.metadata.create_all(bind=engine)
app.add_middleware(
    SessionMiddleware,
    secret_key="student-pass-secret-key-change-this"
)
# CSS, JS AND STATIC FILES
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)

# HTML TEMPLATES
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


# HOME PAGE
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# ADMIN LOGIN PAGE
@app.get("/admin")
def admin_login(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin_login.html",
        context={}
    )


# GUARD LOGIN PAGE
@app.get("/guard")
def guard_login(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="guard_login.html",
        context={}
    )

# GUARD LOGIN
@app.get("/login/guard")
def login_guard(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    if username == "guard" and password == "guard123":
        request.session["role"] = "guard"
        return RedirectResponse(
            url="/guard/students",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="guard_login.html",
        context={"error": "Неверный логин или пароль"}
    )

# ADMIN LOGIN
@app.post("/login/admin")
def login_admin(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    if username == "admin" and password == "admin123":
        request.session["role"] = "admin"
        return RedirectResponse(
            url="/admin/dashboard",
            status_code=303
        )

    return RedirectResponse(
        url="/admin?error=wrong",
        status_code=303
    )


# ADMIN LOGIN
@app.post("/login/admin")
def login_admin(
    username: str = Form(...),
    password: str = Form(...)
):
    if username == "admin" and password == "admin123":
        return RedirectResponse(
            url="/admin/dashboard",
            status_code=303
        )

    return RedirectResponse(
        url="/admin?error=wrong",
        status_code=303
    )


# GUARD LOGIN
@app.post("/login/guard")
def login_guard(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    if username == "guard" and password == "guard123":
        request.session["role"] = "guard"

        return RedirectResponse(
            url="/guard/students",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="guard_login.html",
        context={"error": "Неверный логин или пароль"}
    )


# ADMIN DASHBOARD
@app.get("/admin/dashboard")
def admin_dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin_dashboard.html",
        context={}
    )

    


# ADD STUDENT PAGE
@app.get("/students")
def students_list(request: Request):
    if request.session.get("role") != "admin":
        return RedirectResponse("/admin", status_code=303)
    
    db = SessionLocal()

    try:
        students = db.query(models.Student).all()

        return templates.TemplateResponse(
            request=request,
            name="students.html",
            context={"students": students}
        )
    finally:
        db.close()
# ADD STUDENT PAGE
@app.get("/students/add")
def add_student(request: Request):
    if request.session.get("role") != "admin":
        return RedirectResponse("/admin", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="add_student.html",
        context={}
    )

@app.post("/students/add")
def save_student(
    request:Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    phone: str = Form(""),
    institution_type: str = Form(""),
    institution_name: str = Form(""),
    course: str = Form(""),
    group_name: str = Form(""),
    room_number: str = Form(""),
    paid_from: str = Form(...),
    paid_until: str = Form(...),
    dormitory_number: str = Form(...),
    photo: UploadFile = File(None)
):
    if request.session.get("role") != "admin":
        return RedirectResponse("/admin", status_code=303)

    db = SessionLocal()
    try:
        photo_path = None

        if photo and photo.filename:
            extension = Path(photo.filename).suffix.lower()
            if extension in [".jpg", ".jpeg", ".png", ".webp"]:
                filename = f"{uuid.uuid4()}{extension}"
                file_path = UPLOAD_DIR / filename
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(photo.file, buffer)
                photo_path = f"/static/uploads/{filename}"

        student = models.Student(
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            photo=photo_path,
            institution_type=institution_type,
            institution_name=institution_name,
            course=course,
            group_name=group_name,
            room_number=room_number,
            paid_from=paid_from,
            paid_until=paid_until,
            dormitory_number=dormitory_number
        )

        db.add(student)
        db.commit()

        return RedirectResponse("/students", status_code=303)
    finally:
        db.close()    


# EDIT STUDENT PAGE
@app.get("/students/{student_id}/edit")
def edit_student(request: Request, student_id: int):
    if request.session.get("role") != "admin":
        return RedirectResponse("/admin", status_code=303)

    db = SessionLocal()
    try:
        student = db.query(models.Student).filter(
            models.Student.id == student_id
        ).first()

        if not student:
            return {"message": "Студент не найден"}

        return templates.TemplateResponse(
            request=request,
            name="edit_student.html",
            context={"student": student}
        )
    finally:
        db.close()
   
   # SAVE EDITED STUDENT
@app.post("/students/{student_id}/edit")
def save_edited_student(
    request: Request,
    student_id: int,
    first_name: str = Form(...),
    last_name: str = Form(...),
    phone: str = Form(""),
    institution_type: str = Form(""),
    institution_name: str = Form(""),
    course: str = Form(""),
    group_name: str = Form(""),
    room_number: str = Form(""),
    paid_from: str = Form(...),
    paid_until: str = Form(...),
    dormitory_number: str = Form(...),
    photo: UploadFile = File(None)
):
    if request.session.get("role") != "admin":
        return RedirectResponse("/admin", status_code=303)

    db = SessionLocal()
    try:
        student = db.query(models.Student).filter(
            models.Student.id == student_id
        ).first()

        if not student:
            return {"message": "Студент не найден"}

        student.first_name = first_name
        student.last_name = last_name
        student.phone = phone
        student.institution_type = institution_type
        student.institution_name = institution_name
        student.course = course
        student.group_name = group_name
        student.room_number = room_number
        student.paid_from = paid_from
        student.paid_until = paid_until
        student.dormitory_number = dormitory_number

        if photo and photo.filename:
            extension = Path(photo.filename).suffix.lower()

            if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
                return {"message": "Недопустимый формат фотографии"}

            filename = f"{uuid.uuid4()}{extension}"
            file_path = UPLOAD_DIR / filename

            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(photo.file, buffer)

            student.photo = f"/static/uploads/{filename}"

        db.commit()

        return RedirectResponse(
            url=f"/students/{student_id}",
            status_code=303
        )
    finally:
        db.close()     

# DELETE STUDENT
@app.post("/students/{student_id}/delete")
def delete_student(request: Request, student_id: int):
    if request.session.get("role") != "admin":
        return RedirectResponse("/admin", status_code=303)

    db = SessionLocal()
    try:
        student = db.query(models.Student).filter(
            models.Student.id == student_id
        ).first()

        if not student:
            return {"message": "Студент не найден"}

        db.delete(student)
        db.commit()

        return RedirectResponse("/students", status_code=303)
    finally:
        db.close()

# STUDENT PROFILE
@app.get("/students/{student_id}")
def student_profile(
    student_id: int,
    request: Request,
    source: str = ""
):
    role = request.session.get("role")

    if role not in ["admin", "guard"]:
        return RedirectResponse("/", status_code=303)

    db = SessionLocal()

    try:
        student = db.query(models.Student).filter(
            models.Student.id == student_id
        ).first()

        if not student:
            return {"message": "Студент не найден"}

        return templates.TemplateResponse(
            name="student_profile.html",
            request=request,
            context={
                "student": student,
                "source": source,
                "role": role
            }
        )
    finally:
        db.close()



@app.get("/guard/students")
def guard_students(request: Request):
    if request.session.get("role") != "guard":
        return RedirectResponse("/guard", status_code=303)

    db = SessionLocal()

    try:
        students = db.query(models.Student).all()

        return templates.TemplateResponse(
            name="guard_students.html",
            request=request,
            context={"students": students}
        )
    finally:
        db.close()