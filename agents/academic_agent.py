"""Academic Agent: Specializes in subjects, syllabus, prerequisites, faculty, and curriculum graph.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
from typing import Dict, Any, List
from .base_agent import BaseAgent
from knowledge.knowledge_base import KnowledgeBase
from knowledge.semantic_network import CampusSemanticNetwork


class AcademicAgent(BaseAgent):
    """Answers syllabus queries, checks course prerequisites, and provides curriculum details."""

    def __init__(self, kb: KnowledgeBase, semantic_network: CampusSemanticNetwork):
        super().__init__(
            name="Academic Agent",
            role="Curriculum & Syllabus Specialist",
            description="Inspects syllabus topics, course credits, faculty info, and evaluates prerequisite dependency graphs."
        )
        self.kb = kb
        self.semantic_network = semantic_network

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        query = context.get("query", "").lower()
        student = context.get("student", {})
        self.clear_logs()

        self.log(f"Received query: '{query}'")

        # 1. Match course code or topic
        matched_course = self._extract_course_code(query)

        # 2. Check if prerequisite query
        if any(w in query for w in ["prerequisite", "prereq", "eligible to take", "can i register", "take course", "enroll in"]):
            return self._handle_prerequisite_query(matched_course, student, query)

        # 3. Check if syllabus or topics query
        if any(w in query for w in ["syllabus", "topics", "modules", "curriculum", "what is taught", "subject details"]):
            return self._handle_syllabus_query(matched_course, query)

        # 4. Check if faculty query
        if any(w in query for w in ["faculty", "professor", "teacher", "who teaches", "instructor"]):
            return self._handle_faculty_query(matched_course)

        # 5. Course details
        if matched_course:
            return self._handle_course_details_query(matched_course)

        # 6. Default overview
        return self._handle_general_academic_overview(student)

    def _extract_course_code(self, query: str) -> str:
        courses = self.kb.get_all_courses()
        for code in courses.keys():
            if code.lower() in query:
                return code

        for code, cdata in courses.items():
            words = cdata["name"].lower().split()
            if any(len(w) > 3 and w in query for w in words):
                return code
        return ""

    def _handle_prerequisite_query(self, course_code: str, student: Dict[str, Any], query: str) -> Dict[str, Any]:
        if not course_code:
            course_code = "CS601"

        student_completed = student.get("completed_courses", [])
        self.log(f"Traversing prerequisite graph for course '{course_code}' against completed courses: {student_completed}")

        prereq_result = self.semantic_network.check_prerequisites(course_code, student_completed)

        if not prereq_result["valid_course"]:
            return {
                "agent": self.name,
                "status": "ERROR",
                "summary": prereq_result["reason"],
                "details": prereq_result,
                "logs": self.logs,
            }

        satisfied = prereq_result["satisfied"]
        c_name = prereq_result["course_name"]

        if satisfied:
            summary = (
                f"✅ **Prerequisites Satisfied:** You have fulfilled all curriculum prerequisites for **{course_code} ({c_name})**!\n"
                f"• Direct Prerequisites: `{prereq_result['direct_prerequisites'] or 'None'}`\n"
                f"• Verified Completed Courses: `{prereq_result['completed_prerequisites']}`\n"
                f"You are clear to enroll in this subject."
            )
            reasoning = f"Traversed knowledge graph: all ancestor dependencies for {course_code} are present in student transcript."
        else:
            missing_str = ", ".join(prereq_result["missing_prerequisites"])
            summary = (
                f"❌ **Enrollment Blocked:** You cannot enroll in **{course_code} ({c_name})** yet.\n"
                f"• Missing Prerequisite Courses: `{missing_str}`\n"
                f"• Direct Prerequisites Required: `{prereq_result['direct_prerequisites']}`\n"
                f"Please clear missing foundational courses before enrolling."
            )
            reasoning = f"Transitive graph search identified unsatisfied ancestor node(s): {missing_str}."

        self.log(f"Prerequisite decision: satisfied={satisfied}, missing={prereq_result['missing_prerequisites']}")

        return {
            "agent": self.name,
            "status": "SATISFIED" if satisfied else "MISSING_PREREQUISITES",
            "summary": summary,
            "reasoning": reasoning,
            "details": prereq_result,
            "logs": self.logs,
        }

    def _handle_syllabus_query(self, course_code: str, query: str) -> Dict[str, Any]:
        if not course_code:
            course_code = "CS601"

        cdata = self.kb.get_course(course_code)
        if not cdata:
            return {"agent": self.name, "status": "NOT_FOUND", "summary": f"Course code {course_code} not found."}

        modules_text = "\n".join([f"• Module {i+1}: {m}" for i, m in enumerate(cdata.get("syllabus_modules", []))])
        summary = (
            f"### 📖 Course Syllabus: {course_code} - {cdata['name']}\n"
            f"**Department:** {cdata.get('department')} | **Credits:** {cdata.get('credits')} Credits | **Semester:** {cdata.get('semester')}\n"
            f"**Course Faculty:** {cdata.get('faculty_name', 'Department Faculty')}\n\n"
            f"**Syllabus Outline:**\n{modules_text}\n\n"
            f"**Course Objective:** {cdata.get('description', '')}"
        )

        return {"agent": self.name, "status": "SUCCESS", "summary": summary, "details": cdata, "logs": self.logs}

    def _handle_faculty_query(self, course_code: str) -> Dict[str, Any]:
        if course_code:
            cdata = self.kb.get_course(course_code)
            fac_name = cdata.get("faculty_name", "Assigned Faculty")
            summary = f"**{course_code} - {cdata['name']}** is taught by **{fac_name}**."
            return {"agent": self.name, "status": "SUCCESS", "summary": summary, "details": cdata, "logs": self.logs}

        all_fac = self.kb.get_all_faculty()
        lines = [f"• **{f['name']}** ({f['designation']}) - Office: {f['office']} | Specialization: {f['specialization']}" for f in all_fac.values()]
        summary = "### 👨‍🏫 Department Faculty Directory:\n" + "\n".join(lines)
        return {"agent": self.name, "status": "SUCCESS", "summary": summary, "details": all_fac, "logs": self.logs}

    def _handle_course_details_query(self, course_code: str) -> Dict[str, Any]:
        cdata = self.kb.get_course(course_code)
        summary = (
            f"### 📘 {course_code}: {cdata['name']}\n"
            f"• **Credits:** {cdata.get('credits')} | **Semester:** {cdata.get('semester')}\n"
            f"• **Instructor:** {cdata.get('faculty_name', 'Faculty Staff')}\n"
            f"• **Direct Prerequisites:** {', '.join(cdata.get('prerequisites', [])) or 'None (Open Course)'}\n"
            f"• **Overview:** {cdata.get('description', '')}"
        )
        return {"agent": self.name, "status": "SUCCESS", "summary": summary, "details": cdata, "logs": self.logs}

    def _handle_general_academic_overview(self, student: Dict[str, Any]) -> Dict[str, Any]:
        courses = self.kb.get_all_courses()
        sem = student.get("semester", 6)
        sem_courses = [f"• **{code}**: {d['name']} ({d['credits']} Credits) - Prof: {d.get('faculty_name', 'Staff')}" for code, d in courses.items() if d.get("semester") == sem]
        summary = f"### 📚 Registered Subjects for Semester {sem}:\n" + "\n".join(sem_courses)
        return {"agent": self.name, "status": "SUCCESS", "summary": summary, "details": {"semester": sem}, "logs": self.logs}
