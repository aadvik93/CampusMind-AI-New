"""SQLAlchemy database models for CampusMind AI."""
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()


class Department(Base):
    __tablename__ = "departments"

    code = Column(String(16), primary_key=True)
    name = Column(String(128), nullable=False)
    building = Column(String(64), nullable=True)
    head_of_department = Column(String(64), nullable=True)

    courses = relationship("Course", back_populates="department")
    students = relationship("Student", back_populates="department_rel")


class Faculty(Base):
    __tablename__ = "faculty"

    id = Column(String(16), primary_key=True)
    name = Column(String(64), nullable=False)
    email = Column(String(128), nullable=False)
    designation = Column(String(64), nullable=False)
    department_code = Column(String(16), ForeignKey("departments.code"))
    office = Column(String(32), nullable=True)
    specialization = Column(String(128), nullable=True)

    courses = relationship("Course", back_populates="faculty")


class Course(Base):
    __tablename__ = "courses"

    code = Column(String(16), primary_key=True)
    name = Column(String(128), nullable=False)
    department_code = Column(String(16), ForeignKey("departments.code"))
    semester = Column(Integer, nullable=False)
    credits = Column(Integer, nullable=False)
    faculty_id = Column(String(16), ForeignKey("faculty.id"), nullable=True)
    syllabus_json = Column(Text, nullable=False, default="[]")
    prerequisites_json = Column(Text, nullable=False, default="[]")
    description = Column(Text, nullable=True)

    department = relationship("Department", back_populates="courses")
    faculty = relationship("Faculty", back_populates="courses")
    attendance_records = relationship("AttendanceRecord", back_populates="course")
    internal_marks = relationship("InternalMark", back_populates="course")


class Student(Base):
    __tablename__ = "students"

    student_id = Column(String(16), primary_key=True)
    name = Column(String(64), nullable=False)
    email = Column(String(128), nullable=False)
    department_code = Column(String(16), ForeignKey("departments.code"))
    semester = Column(Integer, nullable=False, default=6)
    cgpa = Column(Float, nullable=False, default=7.0)
    fees_cleared = Column(Boolean, nullable=False, default=True)
    medical_certificate_submitted = Column(Boolean, nullable=False, default=False)
    medical_reason = Column(String(256), nullable=True)
    active_backlogs = Column(Integer, nullable=False, default=0)
    target_career = Column(String(64), nullable=False, default="Data Scientist")
    skills_json = Column(Text, nullable=False, default="[]")
    completed_courses_json = Column(Text, nullable=False, default="[]")

    department_rel = relationship("Department", back_populates="students")
    attendance_records = relationship("AttendanceRecord", back_populates="student", cascade="all, delete-orphan")
    internal_marks = relationship("InternalMark", back_populates="student", cascade="all, delete-orphan")


class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String(16), ForeignKey("students.student_id"), nullable=False)
    course_code = Column(String(16), ForeignKey("courses.code"), nullable=False)
    attended_classes = Column(Integer, nullable=False, default=0)
    total_classes = Column(Integer, nullable=False, default=40)

    student = relationship("Student", back_populates="attendance_records")
    course = relationship("Course", back_populates="attendance_records")


class InternalMark(Base):
    __tablename__ = "internal_marks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String(16), ForeignKey("students.student_id"), nullable=False)
    course_code = Column(String(16), ForeignKey("courses.code"), nullable=False)
    test1_marks = Column(Float, nullable=False, default=15.0)  # Max 20
    test2_marks = Column(Float, nullable=False, default=15.0)  # Max 20
    assignment_marks = Column(Float, nullable=False, default=8.0)  # Max 10
    total_internal = Column(Float, nullable=False, default=38.0)  # Max 50
    max_internal = Column(Float, nullable=False, default=50.0)

    student = relationship("Student", back_populates="internal_marks")
    course = relationship("Course", back_populates="internal_marks")


class ProductionRuleModel(Base):
    __tablename__ = "production_rules"

    id = Column(String(32), primary_key=True)
    name = Column(String(128), nullable=False)
    category = Column(String(32), nullable=False)  # EXAMINATION, ATTENDANCE, CAREER, ACADEMIC
    priority = Column(Integer, nullable=False, default=10)
    conditions_json = Column(Text, nullable=False)
    conclusions_json = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    actor = Column(String(64), nullable=False)
    action = Column(String(64), nullable=False)
    details_json = Column(Text, nullable=True)
