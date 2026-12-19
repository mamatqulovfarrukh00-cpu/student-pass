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
        name="guard_login.html",
        request=request,
        context={"error": "Неверный логин или пароль"}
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
    username: str = Form(...),
    password: str = Form(...)
):
    if username == "guard" and password == "guard123":
        return RedirectResponse(
            url="/students",
            status_code=303
        )

    return RedirectResponse(
        url="/guard?error=wrong",
        status_code=303
    )


# ADMIN DASHBOARD
@app.get("/admin/dashboard")
def admin_dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin_dashboard.html",
        context={}
    )


# STUDENTS LIST
@app.get("/students")
def students_list(request: Request):
    db = SessionLocal()

    try:
        students = db.query(models.Student).all()

        return templates.TemplateResponse(
            name="students.html",
            request=request,
            context={
                "students": students
            }
        )

    finally:
        db.close()
    


# ADD STUDENT PAGE
@app.get("/students/add")
def add_student(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="add_student.html",
        context={}
    )


# EDIT STUDENT PAGE
@app.get("/students/{student_id}/edit")
def edit_student(request: Request, student_id: int):
    return templates.TemplateResponse(
        request=request,
        name="edit_student.html",
        context={
            "student_id": student_id
        }
    )


# STUDENT PROFILE
@app.get("/students/{student_id}")
def student_profile(
    student_id: int,
    request: Request,
    source: str = ""
):
    if request.session.get("role") not in ["admin", "guard"]:
        return RedirectResponse("/guard", status_code=303)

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
                "source": source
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