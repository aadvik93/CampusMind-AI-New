"""FastAPI REST Backend API for CampusMind AI.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from knowledge.knowledge_base import KnowledgeBase
from knowledge.semantic_network import CampusSemanticNetwork
from knowledge.rule_engine import RuleEngine
from agents.academic_agent import AcademicAgent
from agents.attendance_agent import AttendanceAgent
from agents.examination_agent import ExaminationAgent
from agents.career_agent import CareerAgent
from agents.coordinator_agent import CoordinatorAgent

app = FastAPI(
    title="CampusMind AI API",
    description="Multi-Agent Campus Assistant using Symbolic AI and Knowledge Representation (Course: R1UC548B - 2026)",
    version="2.0.0"
)

# Global singletons
kb = KnowledgeBase()
sem_net = CampusSemanticNetwork(kb.get_all_courses(), kb.get_all_careers(), kb.get_all_departments(), kb.get_all_faculty())
rule_engine = RuleEngine(kb.get_rules())

acad_agent = AcademicAgent(kb, sem_net)
att_agent = AttendanceAgent(kb)
exam_agent = ExaminationAgent(kb, rule_engine)
career_agent = CareerAgent(kb, sem_net, rule_engine)
coordinator = CoordinatorAgent(kb, acad_agent, att_agent, exam_agent, career_agent)


# --- Pydantic Schemas ---
class QueryRequest(BaseModel):
    student_id: str = Field(default="STU001", example="STU001")
    query: str = Field(..., example="My attendance is 72%. Am I eligible for semester examination?")


class SimulateAttendanceRequest(BaseModel):
    attended: int = Field(..., example=72)
    total: int = Field(..., example=100)
    future_attended: int = Field(default=10, example=10)
    future_missed: int = Field(default=0, example=0)


class BackwardChainRequest(BaseModel):
    student_id: str = Field(default="STU001", example="STU001")
    goal_key: str = Field(default="exam_eligible", example="exam_eligible")
    target_value: Any = Field(default=True, example=True)


class UpdateStudentRequest(BaseModel):
    key: str = Field(..., example="medical_certificate_submitted")
    value: Any = Field(..., example=True)


# --- REST Endpoints ---
@app.get("/api/health")
def health_check():
    return {
        "status": "HEALTHY",
        "system": "CampusMind AI",
        "course": "R1UC548B - 2026",
        "students_count": len(kb.get_all_student_ids()),
        "courses_count": len(kb.get_all_courses()),
        "rules_count": len(kb.get_rules()),
    }


@app.get("/api/students")
def get_all_students():
    return kb.get_all_students()


@app.get("/api/students/{student_id}")
def get_student(student_id: str):
    stu = kb.get_student(student_id)
    if not stu:
        raise HTTPException(status_code=404, detail="Student not found")
    return stu


@app.post("/api/students/{student_id}/update")
def update_student(student_id: str, req: UpdateStudentRequest):
    success = kb.update_student_attribute(student_id, req.key, req.value)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to update student attribute")
    return {"status": "SUCCESS", "student_id": student_id, "updated_key": req.key, "new_value": req.value}


@app.get("/api/courses")
def get_all_courses():
    return kb.get_all_courses()


@app.get("/api/rules")
def get_all_rules():
    return kb.get_rules()


@app.get("/api/faculty")
def get_all_faculty():
    return kb.get_all_faculty()


@app.post("/api/query")
def process_query(req: QueryRequest):
    context = {"student_id": req.student_id, "query": req.query}
    result = coordinator.process(context)
    return result


@app.post("/api/attendance/simulate")
def simulate_attendance(req: SimulateAttendanceRequest):
    return att_agent.simulate_what_if(req.attended, req.total, req.future_attended, req.future_missed)


@app.post("/api/inference/backward-chain")
def run_backward_chaining(req: BackwardChainRequest):
    stu = kb.get_student(req.student_id)
    if not stu:
        raise HTTPException(status_code=404, detail="Student not found")

    facts = {
        "student_id": req.student_id,
        "attendance_percentage": stu.get("attendance", {}).get("overall_percentage", 0.0),
        "internal_marks": stu.get("internal_marks", {}).get("average_internal", 0.0),
        "fees_cleared": stu.get("fees_cleared", False),
        "medical_certificate_submitted": stu.get("medical_certificate_submitted", False),
        "active_backlogs": stu.get("active_backlogs", 0),
        "cgpa": stu.get("cgpa", 0.0),
    }

    proof_tree = rule_engine.backward_chain(req.goal_key, req.target_value, facts)
    return {
        "student_id": req.student_id,
        "goal": f"{req.goal_key} == {req.target_value}",
        "proof_tree": proof_tree.to_dict()
    }


@app.get("/api/audit-logs")
def get_audit_logs():
    return kb.get_audit_logs(limit=30)
