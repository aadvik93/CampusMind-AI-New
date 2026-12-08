"""Unit tests aligning with R001-R007 production rules."""
import pytest
from database.db import init_db
from knowledge.knowledge_base import KnowledgeBase
from knowledge.semantic_network import CampusSemanticNetwork
from knowledge.rule_engine import RuleEngine
from agents.academic_agent import AcademicAgent
from agents.attendance_agent import AttendanceAgent
from agents.examination_agent import ExaminationAgent
from agents.career_agent import CareerAgent
from agents.coordinator_agent import CoordinatorAgent


@pytest.fixture
def system_components():
    init_db(force_reseed=False)
    kb = KnowledgeBase()
    sem_net = CampusSemanticNetwork(kb.get_all_courses(), kb.get_all_careers(), kb.get_all_departments(), kb.get_all_faculty())
    rule_engine = RuleEngine(kb.get_rules())

    acad = AcademicAgent(kb, sem_net)
    att = AttendanceAgent(kb)
    exam = ExaminationAgent(kb, rule_engine)
    career = CareerAgent(kb, sem_net, rule_engine)
    coordinator = CoordinatorAgent(kb, acad, att, exam, career)

    return {
        "kb": kb,
        "sem_net": sem_net,
        "rule_engine": rule_engine,
        "acad": acad,
        "att": att,
        "exam": exam,
        "career": career,
        "coordinator": coordinator,
    }


def test_knowledge_base_loading(system_components):
    kb = system_components["kb"]
    assert "STU001" in kb.get_all_student_ids()
    assert "CS601" in kb.get_all_courses()
    assert "Data Scientist" in kb.get_all_careers()
    assert len(kb.get_rules()) > 0


def test_rule_exam_01_eligible(system_components):
    """Student with 88% attendance, 35 internal marks, fees paid, 0 backlogs -> R001 ELIGIBLE."""
    rule_engine = system_components["rule_engine"]
    facts = {
        "attendance_percentage": 88.0,
        "internal_marks": 35.0,
        "fees_cleared": True,
        "active_backlogs": 0,
        "medical_certificate_submitted": False,
    }
    result = rule_engine.evaluate(facts, category="EXAMINATION")
    assert result["fired"] is True
    assert result["primary_rule"]["id"] == "R001"
    assert result["conclusion"]["status"] == "ELIGIBLE"


def test_rule_exam_02_medical_condonation(system_components):
    """Student with 72% attendance, 30 internal marks, medical cert -> R002 CONDITIONALLY_ELIGIBLE."""
    rule_engine = system_components["rule_engine"]
    facts = {
        "attendance_percentage": 72.0,
        "internal_marks": 30.0,
        "fees_cleared": True,
        "active_backlogs": 0,
        "medical_certificate_submitted": True,
    }
    result = rule_engine.evaluate(facts, category="EXAMINATION")
    assert result["fired"] is True
    assert result["primary_rule"]["id"] == "R002"
    assert result["conclusion"]["status"] == "CONDITIONALLY_ELIGIBLE"


def test_rule_exam_03_fee_hold(system_components):
    """Student with 78% attendance but fees unpaid -> R003 HELD_FOR_FEES."""
    rule_engine = system_components["rule_engine"]
    facts = {
        "attendance_percentage": 78.0,
        "internal_marks": 32.0,
        "fees_cleared": False,
        "active_backlogs": 0,
        "medical_certificate_submitted": False,
    }
    result = rule_engine.evaluate(facts, category="EXAMINATION")
    assert result["fired"] is True
    assert result["primary_rule"]["id"] == "R003"
    assert result["conclusion"]["status"] == "HELD_FOR_FEES"


def test_rule_exam_04_debarred(system_components):
    """Student with 61% attendance -> R004 DEBARRED."""
    rule_engine = system_components["rule_engine"]
    facts = {
        "attendance_percentage": 61.0,
        "internal_marks": 15.0,
        "fees_cleared": True,
        "active_backlogs": 1,
        "medical_certificate_submitted": False,
    }
    result = rule_engine.evaluate(facts, category="EXAMINATION")
    assert result["fired"] is True
    assert result["primary_rule"]["id"] == "R004"
    assert result["conclusion"]["status"] == "DEBARRED"


def test_semantic_network_prerequisites(system_components):
    """CS601 requires CS201 and CS501."""
    sem_net = system_components["sem_net"]
    res_incomplete = sem_net.check_prerequisites("CS601", ["CS101"])
    assert res_incomplete["satisfied"] is False
    assert "CS201" in res_incomplete["missing_prerequisites"]

    res_complete = sem_net.check_prerequisites("CS601", ["CS101", "CS201", "CS501"])
    assert res_complete["satisfied"] is True


def test_attendance_recovery_math(system_components):
    """Attendance agent correctly computes required classes to reach 75%."""
    att = system_components["att"]
    needed = att.calculate_classes_needed(72, 100, target=0.75)
    assert needed == 12


def test_coordinator_agent_end_to_end(system_components):
    """Coordinator handles student query and provides complete explainable result."""
    coord = system_components["coordinator"]
    context = {
        "query": "My attendance is 72%. Am I eligible for the semester examination?",
        "student_id": "STU001",
    }
    res = coord.process(context)
    assert "EXAMINATION" in res["intents"]
    assert "ATTENDANCE" in res["intents"]
    assert "R002" in str(res["final_answer"]["rules_applied"])
    assert "CONDITIONALLY_ELIGIBLE" in str(res["agent_responses"]["EXAMINATION"]["status"])
