"""Career Agent: Evaluates placement readiness, skill gaps, and learning roadmaps.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
from typing import Dict, Any, List
from .base_agent import BaseAgent
from knowledge.knowledge_base import KnowledgeBase
from knowledge.semantic_network import CampusSemanticNetwork
from knowledge.rule_engine import RuleEngine


class CareerAgent(BaseAgent):
    """Advises students on placement eligibility, skill gap matching, and career roadmaps."""

    def __init__(self, kb: KnowledgeBase, semantic_network: CampusSemanticNetwork, rule_engine: RuleEngine):
        super().__init__(
            name="Career Agent",
            role="Career & Placement Counselor",
            description="Analyzes placement eligibility rules, benchmarks student skills, and generates learning roadmaps."
        )
        self.kb = kb
        self.semantic_network = semantic_network
        self.rule_engine = rule_engine

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        student = context.get("student", {})
        query = context.get("query", "").lower()
        self.clear_logs()

        cgpa = float(student.get("cgpa", 0.0))
        backlogs = int(student.get("active_backlogs", 0))
        skills = student.get("skills", [])
        completed_courses = student.get("completed_courses", [])
        target_career = student.get("target_career", "Data Scientist")

        # Detect if query mentions a specific career track
        for cname in self.kb.get_all_careers().keys():
            if cname.lower() in query:
                target_career = cname
                break

        self.log(f"Evaluating career guidance for {student.get('student_id')}: CGPA={cgpa}, Target='{target_career}'")

        # 1. Placement Rule Inference (Forward Chaining)
        facts = {
            "student_id": student.get("student_id"),
            "cgpa": cgpa,
            "active_backlogs": backlogs,
        }
        placement_res = self.rule_engine.forward_chain(facts, category="CAREER")
        placement_conclusion = placement_res.get("conclusion", {})
        placement_tier = placement_conclusion.get("placement_tier", "EVALUATING")

        # 2. Semantic Network Skill Gap Analysis
        skill_analysis = self.semantic_network.analyze_career_path(
            career_title=target_career,
            student_skills=skills,
            student_completed=completed_courses
        )

        # 3. Formulate structured roadmap
        recommended_courses = skill_analysis.get("recommended_courses", [])
        certifications = skill_analysis.get("certifications", [])
        missing_skills = skill_analysis.get("missing_skills", [])

        roadmap_steps = []
        if missing_skills:
            roadmap_steps.append(f"Phase 1: Acquire foundational missing skills: {', '.join(missing_skills)}.")
        if recommended_courses:
            c_codes = [c["code"] for c in recommended_courses]
            roadmap_steps.append(f"Phase 2: Enroll in key departmental electives: {', '.join(c_codes)}.")
        if certifications:
            roadmap_steps.append(f"Phase 3: Earn industry credentials: {', '.join(certifications)}.")
        roadmap_steps.append(f"Phase 4: Build capstone portfolio project aligned with {target_career}.")

        summary = (
            f"### 💼 Career Guidance: **{target_career}**\n"
            f"• **Placement Eligibility Tier:** `{placement_tier}`\n"
            f"• **Skill Match Score:** `{skill_analysis.get('match_percentage', 0.0)}%`\n"
            f"• **Verified Acquired Skills:** {', '.join(skill_analysis.get('acquired_skills', [])) or 'None recorded'}\n"
            f"• **Identified Skill Gaps:** {', '.join(missing_skills) or 'Zero skill gap! Ready for industry.'}\n\n"
            f"**Suggested Learning Roadmap:**\n" + "\n".join([f"• {step}" for step in roadmap_steps])
        )

        return {
            "agent": self.name,
            "target_career": target_career,
            "placement_tier": placement_tier,
            "placement_status": placement_conclusion.get("placement_status", "UNKNOWN"),
            "placement_reason": placement_res.get("explanation", ""),
            "skill_analysis": skill_analysis,
            "roadmap": roadmap_steps,
            "summary": summary,
            "rule_applied": placement_res.get("primary_rule", {}).get("id") if placement_res.get("primary_rule") else "N/A",
            "logs": self.logs,
        }
