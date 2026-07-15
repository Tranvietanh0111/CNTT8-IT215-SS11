from sqlalchemy import create_engine, Column, String, Integer
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel

app = FastAPI()
DATABASE_URL = "mysql+pymysql://root:vanhdzpro2@localhost:3306/thuchanh"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    bind=engine
)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)
    classroom = Column(String(50), nullable=False)
    email = Column(String(50), nullable=False, unique=True)


# TEst API

@app.get("/")
def home():
    return {
        "message": "API đang chạy"
    }

# API lấy tất cả học sinh


@app.get("/students")
def get_all_student(db: Session = Depends(get_db)):
    studens = db.query(Student).all()
    return {
        "message": "lấy toàn bộ sinh viên thnahf công", "data": studens
    }

# API lấy chitiet sinh vien


@app.get("/students/{student_id}")
def get_student_detail(student_id: int, db: Session = Depends(get_db)):

    student = db.query(Student).filter(Student.id == student_id).first()
    if student is None:
        raise HTTPException(
            status_code=404,
            detail="không tìm thấy sinh viên"
        )
    return {
        "message": "lấy chi tiết sinh viên thnahf công", "data": student
    }


# Api thêm sinh viên
class StudentCreate(BaseModel):
    name: str
    classroom: str
    email: str


@app.post("/students")
def add_student(student: StudentCreate, db: Session = Depends(get_db)):
    new_student = Student(
        name=student.name, classroom=student.classroom, email=student.email)
    db.add(new_student)
    db.commit()
    db.refresh(student)
    return {
        "message": "thêm sinh viên thnahf công", "data": new_student
    }
