"""Examination Agent: Evaluates exam eligibility, internal marks, and hall ticket holds.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
from typing import Dict, Any, List, Optional
from .base_agent import BaseAgent
from knowledge.knowledge_base import KnowledgeBase
from knowledge.rule_engine import RuleEngine, BackwardChainingNode


class ExaminationAgent(BaseAgent):
    """Executes symbolic rules to verify exam eligibility, medical condonation, and internal assessments."""

    def __init__(self, kb: KnowledgeBase, rule_engine: RuleEngine):
        super().__init__(
            name="Examination Agent",
            role="Examination & Ordinance Officer",
            description="Executes production rules to verify exam eligibility, internal marks cutoffs, and hall tickets."
        )
        self.kb = kb
        self.rule_engine = rule_engine

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        student = context.get("student", {})
        self.clear_logs()

        # 1. Assemble facts for working memory
        att_data = student.get("attendance", {})
        im_data = student.get("internal_marks", {})

        att_pct = att_data.get("overall_percentage")
        avg_im = im_data.get("average_internal")
        fees = student.get("fees_cleared")
        med_cert = student.get("medical_certificate_submitted")
        backlogs = student.get("active_backlogs")

        # Missing data check (Return UNKNOWN rather than guessing)
        missing_facts = []
        if att_pct is None:
            missing_facts.append("Attendance Record")
        if avg_im is None:
            missing_facts.append("Internal Assessment Marks")
        if fees is None:
            missing_facts.append("Fee Clearance Status")

        if missing_facts:
            self.log(f"Warning: Missing required facts for student {student.get('student_id')}: {missing_facts}", level="WARNING")
            return {
                "agent": self.name,
                "exam_eligible": False,
                "status": "UNKNOWN",
                "hall_ticket_status": "PENDING_VERIFICATION",
                "rule_applied": "N/A",
                "rule_description": "Data Incomplete",
                "reason": f"Cannot evaluate examination eligibility. Missing information: {', '.join(missing_facts)}.",
                "action_required": "Please submit required documents to the Controller of Examinations.",
                "missing_facts": missing_facts,
                "criteria_checklist": [],
                "logs": self.logs,
            }

        facts = {
            "student_id": student.get("student_id"),
            "attendance_percentage": float(att_pct),
            "internal_marks": float(avg_im),
            "fees_cleared": bool(fees),
            "medical_certificate_submitted": bool(med_cert),
            "active_backlogs": int(backlogs) if backlogs is not None else 0,
            "cgpa": float(student.get("cgpa", 0.0)),
        }

        self.log(f"Assembled facts: Attendance={facts['attendance_percentage']}%, InternalMark={facts['internal_marks']}/50, Fees={facts['fees_cleared']}, MedCert={facts['medical_certificate_submitted']}")

        # 2. Forward Chaining evaluation
        forward_res = self.rule_engine.forward_chain(facts, category="EXAMINATION")
        primary_rule = forward_res.get("primary_rule")
        conclusion = forward_res.get("conclusion", {})

        status = conclusion.get("status", "NO_RULE_MATCHED")
        hall_ticket = conclusion.get("hall_ticket_status", "UNKNOWN")
        is_eligible = conclusion.get("exam_eligible", False)

        # 3. Backward Chaining proof tree for goal: exam_eligible == True
        backward_proof = self.rule_engine.backward_chain("exam_eligible", True, facts)

        # 4. Criteria checklist (Explainable breakdown)
        criteria_checklist = [
            {
                "criterion": "Statutory Attendance (>= 75.0%)",
                "required": ">= 75.0%",
                "actual": f"{facts['attendance_percentage']:.1f}%",
                "passed": facts["attendance_percentage"] >= 75.0 or (facts["attendance_percentage"] >= 65.0 and facts["medical_certificate_submitted"]),
                "note": "Condoned via medical certificate" if (facts["attendance_percentage"] < 75.0 and facts["medical_certificate_submitted"] and facts["attendance_percentage"] >= 65.0) else ""
            },
            {
                "criterion": "Internal Assessment Passing Cutoff (>= 20/50)",
                "required": ">= 20.0 Marks",
                "actual": f"{facts['internal_marks']:.1f} Marks",
                "passed": facts["internal_marks"] >= 20.0,
                "note": "Continuous internal assessment average"
            },
            {
                "criterion": "Administrative Tuition Clearance",
                "required": "Cleared (No Arrears)",
                "actual": "Cleared" if facts["fees_cleared"] else "Dues Pending",
                "passed": facts["fees_cleared"],
                "note": "Finance & accounts verification"
            },
            {
                "criterion": "Active Academic Backlog Limit (<= 2)",
                "required": "<= 2 Active Backlogs",
                "actual": f"{facts['active_backlogs']} Backlogs",
                "passed": facts["active_backlogs"] <= 2,
                "note": "Academic progression rule"
            }
        ]

        action_required = "None. Download Hall Ticket from the Student Portal."
        if status == "CONDITIONALLY_ELIGIBLE":
            action_required = "Submit your approved medical certificate & condonation fee receipt to the Dean of Examinations."
        elif status == "HELD_FOR_FEES":
            action_required = "Pay semester tuition dues at the Finance Accounts Counter to release your hall ticket."
        elif status == "INTERNAL_MARKS_SHORTAGE":
            action_required = "Meet your course instructor to discuss remedial internal assessment re-tests."
        elif status in ["DEBARRED", "DEBARRED_NO_CERTIFICATE"]:
            action_required = "Debarred under statutory university ordinance. Repeat the course in next semester."

        return {
            "agent": self.name,
            "exam_eligible": is_eligible,
            "status": status,
            "hall_ticket_status": hall_ticket,
            "rule_applied": primary_rule.get("id") if primary_rule else "N/A",
            "rule_name": primary_rule.get("name") if primary_rule else "N/A",
            "rule_description": primary_rule.get("explanation") if primary_rule else "N/A",
            "reason": forward_res.get("explanation", ""),
            "action_required": action_required,
            "criteria_checklist": criteria_checklist,
            "forward_chaining_traces": forward_res.get("traces", []),
            "backward_chaining_proof": backward_proof.to_dict(),
            "logs": self.logs,
        }
