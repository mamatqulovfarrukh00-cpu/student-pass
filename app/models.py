from sqlalchemy import Column, Integer, String
from app.database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(30))
    photo = Column(String(255))
    institution_type = Column(String(50))
    institution_name = Column(String(150))
    course = Column(String(30))
    group_name = Column(String(50))
    room_number = Column(String(20))
    paid_from=Column(String(20))
    paid_until = Column(String(20))
    dormitory_number=Column(String(20))