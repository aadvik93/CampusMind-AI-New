"""Multi-Agent module exports."""
from .base_agent import BaseAgent
from .coordinator_agent import CoordinatorAgent
from .academic_agent import AcademicAgent
from .attendance_agent import AttendanceAgent
from .examination_agent import ExaminationAgent
from .career_agent import CareerAgent

__all__ = [
    "BaseAgent",
    "CoordinatorAgent",
    "AcademicAgent",
    "AttendanceAgent",
    "ExaminationAgent",
    "CareerAgent",
]
