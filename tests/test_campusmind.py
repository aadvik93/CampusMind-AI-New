"""Comprehensive test suite for CampusMind AI.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
import pytest
from database.db import init_db, SessionLocal
from database.models import Student, Course, ProductionRuleModel
from knowledge.knowledge_base import KnowledgeBase
from knowledge.semantic_network import CampusSemanticNetwork
from knowledge.rule_engine import RuleEngine
from agents.academic_agent import AcademicAgent
from agents.attendance_agent import AttendanceAgent
from agents.examination_agent import ExaminationAgent
from agents.career_agent import CareerAgent
from agents.coordinator_agent import CoordinatorAgent
from fastapi.testclient import TestClient
from api.main import app


@pytest.fixture(scope="session")
def setup_system():
    init_db(force_reseed=True)
    kb = KnowledgeBase()
    sem_net = CampusSemanticNetwork(kb.get_all_courses(), kb.get_all_careers(), kb.get_all_departments(), kb.get_all_faculty())
    rule_engine = RuleEngine(kb.get_rules())

    acad = AcademicAgent(kb, sem_net)
    att = AttendanceAgent(kb)
    exam = ExaminationAgent(kb, rule_engine)
    career = CareerAgent(kb, sem_net, rule_engine)
    coordinator = CoordinatorAgent(kb, acad, att, exam, career)

    client = TestClient(app)

    return {
        "kb": kb,
        "sem_net": sem_net,
        "rule_engine": rule_engine,
        "acad": acad,
        "att": att,
        "exam": exam,
        "career": career,
        "coordinator": coordinator,
        "client": client,
    }


# 1. Database & Seeding Tests
def test_database_seeding(setup_system):
    kb = setup_system["kb"]
    students = kb.get_all_students()
    assert len(students) >= 10, "Expected at least 10 demonstration students"
    assert "STU001" in students
    assert "STU010" in students

    courses = kb.get_all_courses()
    assert len(courses) >= 5, "Expected at least 5 academic courses"

    faculty = kb.get_all_faculty()
    assert len(faculty) >= 4, "Expected at least 4 faculty members"

    departments = kb.get_all_departments()
    assert len(departments) >= 3, "Expected at least 3 departments"


# 2. Forward Chaining Tests
def test_forward_chaining_standard_eligibility(setup_system):
    rule_engine = setup_system["rule_engine"]
    facts = {
        "attendance_percentage": 88.0,
        "internal_marks": 35.0,
        "fees_cleared": True,
        "active_backlogs": 0,
    }
    res = rule_engine.forward_chain(facts, category="EXAMINATION")
    assert res["fired_rules_count"] > 0
    assert res["conclusion"]["status"] == "ELIGIBLE"
    assert res["conclusion"]["hall_ticket_status"] == "APPROVED"


def test_forward_chaining_medical_condonation(setup_system):
    rule_engine = setup_system["rule_engine"]
    facts = {
        "attendance_percentage": 72.0,
        "internal_marks": 30.0,
        "fees_cleared": True,
        "medical_certificate_submitted": True,
        "active_backlogs": 0,
    }
    res = rule_engine.forward_chain(facts, category="EXAMINATION")
    assert res["fired_rules_count"] > 0
    assert res["conclusion"]["status"] == "CONDITIONALLY_ELIGIBLE"
    assert res["conclusion"]["hall_ticket_status"] == "PROVISIONAL_PENDING_DEAN_SIGN"


def test_forward_chaining_fee_hold(setup_system):
    rule_engine = setup_system["rule_engine"]
    facts = {
        "attendance_percentage": 80.0,
        "internal_marks": 32.0,
        "fees_cleared": False,
        "active_backlogs": 0,
    }
    res = rule_engine.forward_chain(facts, category="EXAMINATION")
    assert res["conclusion"]["status"] == "HELD_FOR_FEES"


def test_forward_chaining_debarment(setup_system):
    rule_engine = setup_system["rule_engine"]
    facts = {
        "attendance_percentage": 58.0,
        "internal_marks": 15.0,
        "fees_cleared": True,
        "active_backlogs": 2,
    }
    res = rule_engine.forward_chain(facts, category="EXAMINATION")
    assert res["conclusion"]["status"] == "DEBARRED"


# 3. Backward Chaining Tests (Goal-Driven Reasoning)
def test_backward_chaining_proves_eligibility(setup_system):
    rule_engine = setup_system["rule_engine"]
    facts = {
        "attendance_percentage": 85.0,
        "internal_marks": 28.0,
        "fees_cleared": True,
        "medical_certificate_submitted": False,
        "active_backlogs": 0,
    }
    proof = rule_engine.backward_chain("exam_eligible", True, facts)
    assert proof.proved is True
    assert proof.rule_id == "R001"


def test_backward_chaining_disproves_shortage(setup_system):
    rule_engine = setup_system["rule_engine"]
    facts = {
        "attendance_percentage": 60.0,
        "internal_marks": 25.0,
        "fees_cleared": True,
        "medical_certificate_submitted": False,
        "active_backlogs": 0,
    }
    proof = rule_engine.backward_chain("exam_eligible", True, facts)
    assert proof.proved is False


def test_backward_chaining_handles_unknown_facts(setup_system):
    rule_engine = setup_system["rule_engine"]
    # Missing attendance fact
    facts = {
        "fees_cleared": True,
    }
    proof = rule_engine.backward_chain("exam_eligible", True, facts)
    assert proof.proved is None, "Expected UNKNOWN/None when required facts are missing"


# 4. Attendance Exact Formula & Simulation Tests
def test_attendance_exact_formula(setup_system):
    att = setup_system["att"]
    # 72 attended out of 100 classes
    # (72 + n) / (100 + n) >= 0.75 -> 0.25n >= 3 -> n = 12
    needed = att.calculate_classes_needed(72, 100, target=0.75)
    assert needed == 12

    # If already at 80% (80/100):
    # 80 / (100 + m) >= 0.75 -> 80 >= 75 + 0.75m -> 0.75m <= 5 -> m = floor(6.66) = 6
    safe = att.calculate_safe_misses(80, 100, target=0.75)
    assert safe == 6


def test_attendance_what_if_simulation(setup_system):
    att = setup_system["att"]
    res = att.simulate_what_if(attended=72, total=100, future_attended=12, future_missed=0)
    assert res["projected_attended"] == 84
    assert res["projected_total"] == 112
    assert res["projected_percentage"] == 75.0
    assert res["meets_75_target"] is True


# 5. Semantic Network Prerequisite Graph Tests
def test_semantic_network_prerequisites(setup_system):
    sem_net = setup_system["sem_net"]
    # CS601 requires CS201 and CS501
    res_incomplete = sem_net.check_prerequisites("CS601", ["CS101", "CS201"])
    assert res_incomplete["satisfied"] is False
    assert "CS501" in res_incomplete["missing_prerequisites"]

    res_complete = sem_net.check_prerequisites("CS601", ["CS101", "CS201", "CS501"])
    assert res_complete["satisfied"] is True


# 6. Coordinator Agent End-to-End Query Test
def test_coordinator_agent_full_query(setup_system):
    coord = setup_system["coordinator"]
    context = {
        "query": "My attendance is 72%. Am I eligible for the semester examination?",
        "student_id": "STU001",
    }
    result = coord.process(context)
    assert "EXAMINATION" in result["intents"]
    assert "ATTENDANCE" in result["intents"]
    assert len(result["delegation_steps"]) >= 2
    assert "CONDITIONALLY_ELIGIBLE" in str(result["agent_responses"]["EXAMINATION"]["status"])


# 7. FastAPI Endpoints Tests
def test_fastapi_endpoints(setup_system):
    client = setup_system["client"]

    # Health check
    res_health = client.get("/api/health")
    assert res_health.status_code == 200
    assert res_health.json()["system"] == "CampusMind AI"

    # Students list
    res_students = client.get("/api/students")
    assert res_students.status_code == 200
    assert len(res_students.json()) >= 10

    # Query endpoint
    res_query = client.post("/api/query", json={
        "student_id": "STU001",
        "query": "Am I eligible for examination?"
    })
    assert res_query.status_code == 200
    assert "final_answer" in res_query.json()

    # Backward chaining endpoint
    res_bc = client.post("/api/inference/backward-chain", json={
        "student_id": "STU001",
        "goal_key": "exam_eligible",
        "target_value": True
    })
    assert res_bc.status_code == 200
    assert "proof_tree" in res_bc.json()
