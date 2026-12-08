"""Coordinator Agent: Master orchestrator delegating queries, managing communication, and synthesizing answers.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
from typing import Dict, Any, List
from .base_agent import BaseAgent
from .academic_agent import AcademicAgent
from .attendance_agent import AttendanceAgent
from .examination_agent import ExaminationAgent
from .career_agent import CareerAgent
from knowledge.knowledge_base import KnowledgeBase


class CoordinatorAgent(BaseAgent):
    """Understands student queries, determines intent, routes to specialized agents, and synthesizes answers."""

    def __init__(
        self,
        kb: KnowledgeBase,
        academic_agent: AcademicAgent,
        attendance_agent: AttendanceAgent,
        examination_agent: ExaminationAgent,
        career_agent: CareerAgent,
    ):
        super().__init__(
            name="Coordinator Agent",
            role="Central Orchestrator & Dispatcher",
            description="Analyzes student intent, delegates to domain agents, records inter-agent messages, and synthesizes explainable answers."
        )
        self.kb = kb
        self.academic_agent = academic_agent
        self.attendance_agent = attendance_agent
        self.examination_agent = examination_agent
        self.career_agent = career_agent

    def classify_intent(self, query: str) -> List[str]:
        """Classify student natural-language query into domain intents using symbolic rule-based matching."""
        q = query.lower()
        intents = set()

        # Examination intent
        if any(w in q for w in ["exam", "eligible", "eligibility", "hall ticket", "debarred", "admit card", "detention"]):
            intents.add("EXAMINATION")
            intents.add("ATTENDANCE")  # Examination eligibility inherently requires attendance data

        # Attendance intent
        if any(w in q for w in ["attendance", "percent", "%", "shortfall", "shortage", "bunk", "classes needed", "miss classes", "calculate attendance"]):
            intents.add("ATTENDANCE")

        # Academic / Syllabus / Prerequisite intent
        if any(w in q for w in ["syllabus", "prerequisite", "prereq", "course", "subject", "credits", "curriculum", "topics", "can i take", "faculty", "professor"]):
            intents.add("ACADEMIC")

        # Career / Placement intent
        if any(w in q for w in ["career", "placement", "job", "internship", "skill", "cgpa cutoff", "data scientist", "web developer", "cloud", "roadmap"]):
            intents.add("CAREER")

        # Broad overview queries
        if any(w in q for w in ["status", "overview", "profile", "summary", "audit", "all", "everything"]):
            return ["EXAMINATION", "ATTENDANCE", "ACADEMIC", "CAREER"]

        return list(intents)

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        query = context.get("query", "").strip()
        student_id = context.get("student_id", "STU001")
        self.clear_logs()

        # 1. Ambiguity & Empty Check
        if not query:
            return {
                "coordinator": self.name,
                "status": "CLARIFICATION_REQUIRED",
                "final_answer": {
                    "markdown_text": "Please enter a specific campus query. For example: *'Am I eligible for exams?'* or *'How many classes do I need to reach 75%?'*.",
                    "rules_applied": [],
                    "reasoning_trail": []
                },
                "delegation_steps": [],
                "agent_responses": {},
                "coordinator_logs": self.logs,
            }

        # 2. Retrieve student facts from Knowledge Base
        student = self.kb.get_student(student_id)
        if not student:
            return {
                "coordinator": self.name,
                "error": f"Student ID '{student_id}' not found in campus database.",
                "logs": self.logs,
            }

        context["student"] = student
        intents = self.classify_intent(query)

        # Ambiguous query fallback
        if not intents:
            intents = ["EXAMINATION", "ATTENDANCE"]  # Sensible default
            self.log(f"Ambiguous query '{query}'. Defaulting intent to Examination & Attendance.", level="INFO")
        else:
            self.log(f"Received query: '{query}' from student {student['name']} ({student_id})")
            self.log(f"Classified intents: {intents}")

        agent_responses: Dict[str, Any] = {}
        delegation_steps: List[Dict[str, str]] = []

        # 3. Dispatch to Attendance Agent
        if "ATTENDANCE" in intents:
            self.log("Dispatching to Attendance Agent for metrics and recovery formula...")
            att_resp = self.attendance_agent.process(context)
            agent_responses["ATTENDANCE"] = att_resp
            delegation_steps.append({
                "agent": self.attendance_agent.name,
                "action": "Calculated attendance percentage and shortage/recovery target",
                "summary": att_resp.get("summary", "")
            })

        # 4. Dispatch to Examination Agent
        if "EXAMINATION" in intents:
            self.log("Dispatching to Examination Agent for production rule evaluation...")
            exam_resp = self.examination_agent.process(context)
            agent_responses["EXAMINATION"] = exam_resp
            delegation_steps.append({
                "agent": self.examination_agent.name,
                "action": f"Executed Rule Engine: Fired {exam_resp.get('rule_applied')}",
                "summary": f"Status: {exam_resp.get('status')}. Reason: {exam_resp.get('reason')}"
            })

        # 5. Dispatch to Academic Agent
        if "ACADEMIC" in intents:
            self.log("Dispatching to Academic Agent for prerequisite and syllabus graph query...")
            acad_resp = self.academic_agent.process(context)
            agent_responses["ACADEMIC"] = acad_resp
            delegation_steps.append({
                "agent": self.academic_agent.name,
                "action": "Traversed curriculum semantic network & syllabus",
                "summary": acad_resp.get("summary", "")
            })

        # 6. Dispatch to Career Agent
        if "CAREER" in intents:
            self.log("Dispatching to Career Agent for skill gap and placement rules...")
            career_resp = self.career_agent.process(context)
            agent_responses["CAREER"] = career_resp
            delegation_steps.append({
                "agent": self.career_agent.name,
                "action": f"Evaluated placement tier {career_resp.get('placement_tier')} and skill gaps",
                "summary": career_resp.get("summary", "")
            })

        # 7. Synthesize Explainable Answer
        final_answer = self._synthesize_final_verdict(query, student, agent_responses)
        self.log("Synthesized final explainable answer and recorded agent trace.")

        # Log to Audit trail in KB
        self.kb.add_audit_log(
            actor=f"Student:{student_id}",
            action="QUERY_PROCESSED",
            details={"query": query, "intents": intents, "status": agent_responses.get("EXAMINATION", {}).get("status", "OK")}
        )

        return {
            "query": query,
            "student": student,
            "intents": intents,
            "delegation_steps": delegation_steps,
            "agent_responses": agent_responses,
            "final_answer": final_answer,
            "coordinator_logs": self.logs,
        }

    def _synthesize_final_verdict(self, query: str, student: Dict[str, Any], responses: Dict[str, Any]) -> Dict[str, Any]:
        """Combine specialized agent responses into an explainable collegiate response."""
        parts = []
        rules_applied = []
        reasoning_trail = []

        if "EXAMINATION" in responses:
            exam = responses["EXAMINATION"]
            is_elig = exam.get("exam_eligible", False)
            status_text = "✅ **ELIGIBLE FOR SEMESTER EXAMINATIONS**" if is_elig else f"⚠️ **{exam.get('status')}**"
            parts.append(f"### 📋 Examination Eligibility Verdict\n{status_text}\n• **Hall Ticket Status:** `{exam.get('hall_ticket_status')}`\n• **Action Required:** {exam.get('action_required')}")
            if exam.get("rule_applied") != "N/A":
                rules_applied.append(f"{exam.get('rule_applied')} ({exam.get('rule_name')}): {exam.get('rule_description')}")
            reasoning_trail.append(f"Examination Ordinance: {exam.get('reason')}")

        if "ATTENDANCE" in responses:
            att = responses["ATTENDANCE"]
            parts.append(f"### 📊 Attendance Analytics\n{att.get('summary')}")
            if att.get("course_shortfalls"):
                c_lines = [f"• **{c['course']} ({c['name']}):** {c['percentage']}% (Need {c['classes_needed']} consecutive classes)" for c in att["course_shortfalls"]]
                parts.append("**Subject Attendance Shortages (< 75%):**\n" + "\n".join(c_lines))

        if "ACADEMIC" in responses:
            acad = responses["ACADEMIC"]
            parts.append(f"{acad.get('summary')}")
            if "reasoning" in acad:
                reasoning_trail.append(f"Academic Graph Reasoning: {acad['reasoning']}")

        if "CAREER" in responses:
            car = responses["CAREER"]
            parts.append(f"{car.get('summary')}")
            if car.get("rule_applied") != "N/A":
                rules_applied.append(f"{car.get('rule_applied')}: {car.get('placement_reason')}")
            reasoning_trail.append(f"Placement Reasoning: {car.get('placement_reason')}")

        return {
            "markdown_text": "\n\n".join(parts),
            "rules_applied": rules_applied,
            "reasoning_trail": reasoning_trail,
        }
