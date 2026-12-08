"""Attendance Agent: Computes attendance stats, mathematical recovery, and what-if simulations.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
from typing import Dict, Any, List, Optional
import math
from .base_agent import BaseAgent
from knowledge.knowledge_base import KnowledgeBase


class AttendanceAgent(BaseAgent):
    """Tracks attendance metrics, determines shortages, and calculates recovery targets."""

    def __init__(self, kb: KnowledgeBase):
        super().__init__(
            name="Attendance Agent",
            role="Attendance Analytics & Simulation Specialist",
            description="Computes attendance percentages, solves recovery equations, and conducts what-if simulations."
        )
        self.kb = kb
        self.standard_target = 0.75  # 75%
        self.condonation_threshold = 0.65  # 65%

    def calculate_classes_needed(self, attended: int, total: int, target: float = 0.75) -> int:
        """Solves (attended + n) / (total + n) >= target for integer n >= 0.
        Formula:
          attended + n >= target * total + target * n
          n * (1 - target) >= target * total - attended
          n = ceil((target * total - attended) / (1 - target))
        """
        if total <= 0:
            return 0
        current_pct = attended / total
        if current_pct >= target:
            return 0
        numerator = (target * total) - attended
        denominator = 1.0 - target
        if denominator <= 0:
            return 0
        return max(0, math.ceil(numerator / denominator))

    def calculate_safe_misses(self, attended: int, total: int, target: float = 0.75) -> int:
        """Solves attended / (total + m) >= target for integer m >= 0.
        attended >= target * (total + m)
        m <= (attended - target * total) / target
        """
        if total <= 0 or (attended / total) < target:
            return 0
        numerator = attended - (target * total)
        return max(0, math.floor(numerator / target))

    def simulate_what_if(self, attended: int, total: int, future_attended: int, future_missed: int) -> Dict[str, Any]:
        """Perform what-if simulation for hypothetical future attendance."""
        new_attended = attended + future_attended
        new_total = total + future_attended + future_missed
        new_pct = (new_attended / new_total * 100.0) if new_total > 0 else 0.0

        current_pct = (attended / total * 100.0) if total > 0 else 0.0
        delta = new_pct - current_pct

        return {
            "initial_percentage": round(current_pct, 1),
            "projected_percentage": round(new_pct, 1),
            "delta_percentage": round(delta, 1),
            "projected_attended": new_attended,
            "projected_total": new_total,
            "meets_75_target": new_pct >= 75.0,
            "status": "IMPROVED" if delta > 0 else ("DECLINED" if delta < 0 else "UNCHANGED")
        }

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        student = context.get("student", {})
        query = context.get("query", "").lower()
        self.clear_logs()

        att_data = student.get("attendance", {})
        overall_pct = att_data.get("overall_percentage", 0.0)
        attended = att_data.get("attended_classes", 0)
        total = att_data.get("total_classes", 0)

        self.log(f"Evaluating attendance for student {student.get('student_id')}: {attended}/{total} classes ({overall_pct}%)")

        # Rigorous recovery formula
        needed_for_75 = self.calculate_classes_needed(attended, total, target=0.75)
        safe_misses = self.calculate_safe_misses(attended, total, target=0.75)

        # Subject-wise analysis
        course_shortfalls = []
        for ccode, cstats in att_data.get("courses", {}).items():
            c_att = cstats.get("attended", 0)
            c_tot = cstats.get("total", 0)
            c_pct = cstats.get("percentage", 0.0)
            c_need = self.calculate_classes_needed(c_att, c_tot, target=0.75)
            c_safe = self.calculate_safe_misses(c_att, c_tot, target=0.75)

            if c_pct < 75.0:
                course_shortfalls.append({
                    "course": ccode,
                    "name": cstats.get("name"),
                    "percentage": c_pct,
                    "attended": c_att,
                    "total": c_tot,
                    "classes_needed": c_need,
                })

        # Generate collegiate explanation
        if overall_pct >= 75.0:
            summary = (
                f"Your aggregate attendance is **{overall_pct:.1f}%** ({attended}/{total} classes), "
                f"which complies with the statutory 75.0% minimum university requirement."
            )
            if safe_misses > 0:
                summary += f"\n• **Attendance Cushion:** You can afford to miss up to **{safe_misses}** class(es) while remaining at or above 75.0%."
        elif overall_pct >= 65.0:
            summary = (
                f"SHORTAGE WARNING: Your aggregate attendance is **{overall_pct:.1f}%** ({attended}/{total} classes).\n"
                f"• Deficit: **{75.0 - overall_pct:.1f}%** below standard requirement.\n"
                f"• Mandatory Recovery: Using the formula $(x+n)/(y+n) \\ge 0.75$, you must attend **{needed_for_75}** consecutive classes without any absence to restore 75%."
            )
        else:
            summary = (
                f"CRITICAL SHORTAGE / DETENTION RISK: Aggregate attendance is **{overall_pct:.1f}%** ({attended}/{total} classes).\n"
                f"• Below absolute 65.0% minimum threshold by **{65.0 - overall_pct:.1f}%**.\n"
                f"• Consecutive classes required for 75%: **{needed_for_75}** classes."
            )

        self.log(f"Attendance calculation complete: needed_for_75={needed_for_75}, safe_misses={safe_misses}")

        return {
            "agent": self.name,
            "overall_percentage": overall_pct,
            "attended_classes": attended,
            "total_classes": total,
            "meets_threshold": overall_pct >= 75.0,
            "classes_needed_for_75": needed_for_75,
            "safe_misses_allowed": safe_misses,
            "course_shortfalls": course_shortfalls,
            "summary": summary,
            "logs": self.logs,
        }
