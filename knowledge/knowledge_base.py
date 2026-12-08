"""Central Knowledge Base integrating SQLite database with in-memory caching.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from database.db import SessionLocal, init_db
from database.models import (
    Student, Course, Faculty, Department, AttendanceRecord,
    InternalMark, ProductionRuleModel, AuditLog
)


class KnowledgeBase:
    """Unified repository managing student facts, courses, faculty, and production rules."""

    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            self.data_dir = Path(__file__).resolve().parent.parent / "data"
        else:
            self.data_dir = Path(data_dir)

        # Initialize SQLite database if needed
        init_db()

        self.students: Dict[str, Any] = {}
        self.courses: Dict[str, Any] = {}
        self.careers: Dict[str, Any] = {}
        self.raw_rules: List[Dict[str, Any]] = []
        self.departments: Dict[str, Any] = {}
        self.faculty: Dict[str, Any] = {}

        self.reload_all()

    def reload_all(self) -> None:
        """Fetch latest state from SQLite database and fallback to JSON files."""
        # 1. Load from DB
        db = SessionLocal()
        try:
            # Load departments
            db_depts = db.query(Department).all()
            self.departments = {
                d.code: {
                    "code": d.code,
                    "name": d.name,
                    "building": d.building,
                    "head": d.head_of_department
                }
                for d in db_depts
            }

            # Load faculty
            db_fac = db.query(Faculty).all()
            self.faculty = {
                f.id: {
                    "id": f.id,
                    "name": f.name,
                    "email": f.email,
                    "designation": f.designation,
                    "department_code": f.department_code,
                    "office": f.office,
                    "specialization": f.specialization
                }
                for f in db_fac
            }

            # Load courses
            db_courses = db.query(Course).all()
            self.courses = {}
            for c in db_courses:
                prereqs = json.loads(c.prerequisites_json) if c.prerequisites_json else []
                syllabus = json.loads(c.syllabus_json) if c.syllabus_json else []
                self.courses[c.code] = {
                    "code": c.code,
                    "name": c.name,
                    "department": c.department_code,
                    "semester": c.semester,
                    "credits": c.credits,
                    "faculty_id": c.faculty_id,
                    "faculty_name": self.faculty.get(c.faculty_id, {}).get("name", "Faculty Staff"),
                    "prerequisites": prereqs,
                    "syllabus_modules": syllabus,
                    "description": c.description,
                }

            # Load students
            db_students = db.query(Student).all()
            self.students = {}
            for s in db_students:
                skills = json.loads(s.skills_json) if s.skills_json else []
                completed = json.loads(s.completed_courses_json) if s.completed_courses_json else []

                # Compile attendance
                att_records = db.query(AttendanceRecord).filter(AttendanceRecord.student_id == s.student_id).all()
                tot_att = sum(r.attended_classes for r in att_records)
                tot_cls = sum(r.total_classes for r in att_records)
                overall_pct = (tot_att / tot_cls * 100.0) if tot_cls > 0 else 0.0

                course_att = {}
                for r in att_records:
                    pct = (r.attended_classes / r.total_classes * 100.0) if r.total_classes > 0 else 0.0
                    c_name = self.courses.get(r.course_code, {}).get("name", r.course_code)
                    course_att[r.course_code] = {
                        "name": c_name,
                        "attended": r.attended_classes,
                        "total": r.total_classes,
                        "percentage": round(pct, 1)
                    }

                # Compile internal marks
                mark_records = db.query(InternalMark).filter(InternalMark.student_id == s.student_id).all()
                tot_marks = sum(m.total_internal for m in mark_records)
                avg_internal = (tot_marks / len(mark_records)) if mark_records else 0.0
                course_marks = {
                    m.course_code: {
                        "test1": m.test1_marks,
                        "test2": m.test2_marks,
                        "assignment": m.assignment_marks,
                        "total": m.total_internal,
                        "max": m.max_internal
                    }
                    for m in mark_records
                }

                self.students[s.student_id] = {
                    "student_id": s.student_id,
                    "name": s.name,
                    "email": s.email,
                    "department": s.department_code,
                    "semester": s.semester,
                    "cgpa": s.cgpa,
                    "fees_cleared": s.fees_cleared,
                    "medical_certificate_submitted": s.medical_certificate_submitted,
                    "medical_reason": s.medical_reason,
                    "active_backlogs": s.active_backlogs,
                    "target_career": s.target_career,
                    "skills": skills,
                    "completed_courses": completed,
                    "attendance": {
                        "overall_percentage": round(overall_pct, 1),
                        "attended_classes": tot_att,
                        "total_classes": tot_cls,
                        "courses": course_att
                    },
                    "internal_marks": {
                        "average_internal": round(avg_internal, 1),
                        "courses": course_marks
                    }
                }

            # Load production rules from DB
            db_rules = db.query(ProductionRuleModel).filter(ProductionRuleModel.is_active == True).all()
            self.raw_rules = []
            for r in db_rules:
                self.raw_rules.append({
                    "id": r.id,
                    "name": r.name,
                    "category": r.category,
                    "priority": r.priority,
                    "conditions": json.loads(r.conditions_json),
                    "conclusions": json.loads(r.conclusions_json),
                    "explanation": r.explanation,
                    "description": r.explanation,
                })

            # Load careers from JSON
            careers_file = self.data_dir / "careers.json"
            if careers_file.exists():
                with open(careers_file, "r", encoding="utf-8") as f:
                    self.careers = json.load(f)

        finally:
            db.close()

    def get_student(self, student_id: str) -> Optional[Dict[str, Any]]:
        return self.students.get(student_id)

    def get_all_student_ids(self) -> List[str]:
        return list(self.students.keys())

    def get_all_students(self) -> Dict[str, Any]:
        return self.students

    def get_course(self, course_code: str) -> Optional[Dict[str, Any]]:
        return self.courses.get(course_code)

    def get_all_courses(self) -> Dict[str, Any]:
        return self.courses

    def get_all_faculty(self) -> Dict[str, Any]:
        return self.faculty

    def get_all_departments(self) -> Dict[str, Any]:
        return self.departments

    def get_career(self, career_title: str) -> Optional[Dict[str, Any]]:
        return self.careers.get(career_title)

    def get_all_careers(self) -> Dict[str, Any]:
        return self.careers

    def get_rules(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        if category:
            return [r for r in self.raw_rules if r.get("category") == category]
        return self.raw_rules

    def update_student_attribute(self, student_id: str, key: str, value: Any) -> bool:
        """Update attribute in memory and persist to SQLite."""
        if student_id not in self.students:
            return False

        self.students[student_id][key] = value

        # Sync to DB
        db = SessionLocal()
        try:
            s = db.query(Student).filter(Student.student_id == student_id).first()
            if s and hasattr(s, key):
                setattr(s, key, value)
                db.commit()
                return True
        finally:
            db.close()
        return True

    def add_audit_log(self, actor: str, action: str, details: Dict[str, Any]) -> None:
        db = SessionLocal()
        try:
            log = AuditLog(actor=actor, action=action, details_json=json.dumps(details))
            db.add(log)
            db.commit()
        finally:
            db.close()

    def get_audit_logs(self, limit: int = 25) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            logs = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(limit).all()
            return [
                {
                    "id": l.id,
                    "timestamp": l.timestamp.strftime("%Y-%m-%d %H:%M:%S") if l.timestamp else "",
                    "actor": l.actor,
                    "action": l.action,
                    "details": json.loads(l.details_json) if l.details_json else {}
                }
                for l in logs
            ]
        finally:
            db.close()
