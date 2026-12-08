"""Database connection, initialization, and realistic demonstration seeder."""
import json
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from .models import (
    Base, Department, Faculty, Course, Student,
    AttendanceRecord, InternalMark, ProductionRuleModel, AuditLog
)

DB_PATH = Path(__file__).resolve().parent.parent / "campusmind.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Dependency helper for database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db(force_reseed: bool = False):
    """Initialize database tables and seed with demonstration data if empty."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        student_count = db.query(Student).count()
        if student_count == 0 or force_reseed:
            seed_demo_data(db)
    finally:
        db.close()


def seed_demo_data(db: Session):
    """Seed comprehensive university sample dataset (all marked as demonstration data)."""
    # Clear existing if force reseed
    db.query(AttendanceRecord).delete()
    db.query(InternalMark).delete()
    db.query(Course).delete()
    db.query(Faculty).delete()
    db.query(Student).delete()
    db.query(Department).delete()
    db.query(ProductionRuleModel).delete()
    db.commit()

    # 1. 3 Academic Departments
    depts = [
        Department(code="CSE", name="Computer Science & Engineering", building="Turing Hall Block A", head_of_department="Dr. Vikram Sen"),
        Department(code="IT", name="Information Technology", building="Lovelace Complex Block B", head_of_department="Dr. Shalini Rao"),
        Department(code="MATH", name="Mathematics & Computational Data", building="Ramanujan Tower Block C", head_of_department="Dr. K. N. Murthy"),
    ]
    db.add_all(depts)
    db.commit()

    # 2. 4 Faculty Members
    faculty_members = [
        Faculty(id="FAC001", name="Dr. Vikram Sen", email="vsen@campus.edu", designation="Professor & HOD", department_code="CSE", office="A-301", specialization="Artificial Intelligence & Knowledge Systems"),
        Faculty(id="FAC002", name="Dr. Shalini Rao", email="srao@campus.edu", designation="Associate Professor", department_code="IT", office="B-204", specialization="Database Systems & Big Data"),
        Faculty(id="FAC003", name="Prof. Rajesh K.", email="rk@campus.edu", designation="Assistant Professor", department_code="CSE", office="A-112", specialization="Computer Networks & Cybersecurity"),
        Faculty(id="FAC004", name="Dr. Meera Nambiar", email="mnambiar@campus.edu", designation="Professor", department_code="MATH", office="C-402", specialization="Discrete Mathematics & Graph Theory"),
    ]
    db.add_all(faculty_members)
    db.commit()

    # 3. 6 Comprehensive Academic Courses
    courses = [
        Course(
            code="CS101",
            name="Programming Fundamentals",
            department_code="CSE",
            semester=1,
            credits=4,
            faculty_id="FAC001",
            prerequisites_json=json.dumps([]),
            syllabus_json=json.dumps(["Control Structures & Logic", "Functions & Modular Code", "Pointers & Arrays", "File Handling"]),
            description="Foundational procedural programming and algorithmic problem solving."
        ),
        Course(
            code="CS201",
            name="Data Structures & Algorithms",
            department_code="CSE",
            semester=2,
            credits=4,
            faculty_id="FAC001",
            prerequisites_json=json.dumps(["CS101"]),
            syllabus_json=json.dumps(["Linear Lists & Queues", "Trees & Balanced AVL Trees", "Graphs, BFS & DFS", "Asymptotic Complexity & Sorting"]),
            description="Advanced data structures, algorithmic design principles, and computational complexity."
        ),
        Course(
            code="CS401",
            name="Database Management Systems",
            department_code="IT",
            semester=4,
            credits=4,
            faculty_id="FAC002",
            prerequisites_json=json.dumps(["CS201"]),
            syllabus_json=json.dumps(["Relational Model & Algebra", "SQL & Query Optimization", "Normalization 1NF-BCNF", "Transactions & ACID"]),
            description="Relational database design, query processing, concurrency, and indexing."
        ),
        Course(
            code="CS501",
            name="Discrete Mathematics & Probability",
            department_code="MATH",
            semester=3,
            credits=3,
            faculty_id="FAC004",
            prerequisites_json=json.dumps([]),
            syllabus_json=json.dumps(["Propositional & Predicate Logic", "Set Relations & Functions", "Graph Theory & Combinatorics", "Bayesian Probability"]),
            description="Mathematical logic, graph theory, and formal reasoning for computer science."
        ),
        Course(
            code="CS601",
            name="Artificial Intelligence & Knowledge Representation",
            department_code="CSE",
            semester=6,
            credits=4,
            faculty_id="FAC001",
            prerequisites_json=json.dumps(["CS201", "CS501"]),
            syllabus_json=json.dumps(["State Space Search & A*", "First-Order Logic & KR", "Forward & Backward Chaining", "Semantic Networks & Multi-Agents"]),
            description="Core symbolic AI, production rules, semantic nets, and multi-agent coordination."
        ),
        Course(
            code="CS603",
            name="Computer Networks & Protocols",
            department_code="CSE",
            semester=6,
            credits=4,
            faculty_id="FAC003",
            prerequisites_json=json.dumps(["CS201"]),
            syllabus_json=json.dumps(["OSI & TCP/IP Reference Layers", "IP Addressing & Subnetting", "TCP Congestion Control", "Network Security & TLS"]),
            description="Network protocols, routing algorithms, socket communication, and transport security."
        ),
    ]
    db.add_all(courses)
    db.commit()

    # 4. 10 Diverse Student Profiles (Demonstration Data)
    students_data = [
        {
            "id": "STU001",
            "name": "Aarav Sharma",
            "email": "aarav.sharma@campus.edu",
            "dept": "CSE",
            "sem": 6,
            "cgpa": 8.4,
            "fees": True,
            "med_cert": True,
            "med_reason": "Hospitalization for viral dengue fever",
            "backlogs": 0,
            "career": "Data Scientist",
            "skills": ["Python", "Machine Learning", "SQL", "Data Structures"],
            "completed": ["CS101", "CS201", "CS401", "CS501"],
            "att": {"CS601": (28, 40), "CS401": (30, 40), "CS603": (14, 20)},  # total 72/100 = 72%
            "marks": {"CS601": (18, 17, 9), "CS401": (16, 18, 8), "CS603": (15, 14, 8)}
        },
        {
            "id": "STU002",
            "name": "Priya Patel",
            "email": "priya.patel@campus.edu",
            "dept": "CSE",
            "sem": 6,
            "cgpa": 6.8,
            "fees": True,
            "med_cert": False,
            "med_reason": None,
            "backlogs": 1,
            "career": "Full Stack Web Developer",
            "skills": ["HTML", "CSS", "Basic JavaScript"],
            "completed": ["CS101", "CS201"],
            "att": {"CS601": (22, 40), "CS401": (26, 40), "CS603": (13, 20)},  # total 61/100 = 61%
            "marks": {"CS601": (11, 10, 6), "CS401": (12, 13, 6), "CS603": (10, 11, 5)}
        },
        {
            "id": "STU003",
            "name": "Rohan Gupta",
            "email": "rohan.gupta@campus.edu",
            "dept": "CSE",
            "sem": 6,
            "cgpa": 9.2,
            "fees": True,
            "med_cert": False,
            "med_reason": None,
            "backlogs": 0,
            "career": "Cloud Solutions Architect",
            "skills": ["Python", "Java", "Docker", "Kubernetes", "AWS", "FastAPI"],
            "completed": ["CS101", "CS201", "CS401", "CS501"],
            "att": {"CS601": (38, 40), "CS401": (36, 40), "CS603": (19, 20)},  # total 93/100 = 93%
            "marks": {"CS601": (20, 19, 10), "CS401": (19, 19, 10), "CS603": (18, 18, 9)}
        },
        {
            "id": "STU004",
            "name": "Neha Verma",
            "email": "neha.verma@campus.edu",
            "dept": "IT",
            "sem": 6,
            "cgpa": 7.6,
            "fees": False,  # Unpaid fee test case
            "med_cert": False,
            "med_reason": None,
            "backlogs": 0,
            "career": "Business Analyst",
            "skills": ["Python", "SQL", "Tableau", "Excel"],
            "completed": ["CS101", "CS201", "CS401"],
            "att": {"CS601": (32, 40), "CS401": (33, 40), "CS603": (16, 20)},  # total 81/100 = 81%
            "marks": {"CS601": (16, 17, 8), "CS401": (17, 18, 9), "CS603": (15, 16, 8)}
        },
        {
            "id": "STU005",
            "name": "Karan Mehra",
            "email": "karan.mehra@campus.edu",
            "dept": "CSE",
            "sem": 6,
            "cgpa": 8.0,
            "fees": True,
            "med_cert": False,
            "med_reason": None,
            "backlogs": 0,
            "career": "AI / Machine Learning Engineer",
            "skills": ["Python", "Machine Learning", "PyTorch", "Data Structures"],
            "completed": ["CS101", "CS201", "CS501"],
            "att": {"CS601": (31, 40), "CS401": (30, 40), "CS603": (15, 20)},  # total 76/100 = 76%
            "marks": {"CS601": (17, 16, 8), "CS401": (16, 15, 8), "CS603": (14, 15, 7)}
        },
        {
            "id": "STU006",
            "name": "Ananya Joshi",
            "email": "ananya.joshi@campus.edu",
            "dept": "IT",
            "sem": 6,
            "cgpa": 7.1,
            "fees": True,
            "med_cert": True,
            "med_reason": "Sports council participation certificate",
            "backlogs": 0,
            "career": "Full Stack Web Developer",
            "skills": ["JavaScript", "React", "Node.js", "Git"],
            "completed": ["CS101", "CS201", "CS401"],
            "att": {"CS601": (27, 40), "CS401": (28, 40), "CS603": (14, 20)},  # total 69/100 = 69%
            "marks": {"CS601": (15, 14, 7), "CS401": (15, 16, 8), "CS603": (13, 14, 7)}
        },
        {
            "id": "STU007",
            "name": "Vikramaditya Roy",
            "email": "vikram.roy@campus.edu",
            "dept": "CSE",
            "sem": 6,
            "cgpa": 5.9,
            "fees": False,
            "med_cert": False,
            "med_reason": None,
            "backlogs": 3,
            "career": "Software Engineer",
            "skills": ["Basic C", "SQL"],
            "completed": ["CS101"],
            "att": {"CS601": (20, 40), "CS401": (22, 40), "CS603": (10, 20)},  # total 52/100 = 52%
            "marks": {"CS601": (8, 9, 4), "CS401": (9, 10, 5), "CS603": (7, 8, 4)}
        },
        {
            "id": "STU008",
            "name": "Divya Krishnan",
            "email": "divya.krishnan@campus.edu",
            "dept": "CSE",
            "sem": 6,
            "cgpa": 8.7,
            "fees": True,
            "med_cert": False,
            "med_reason": None,
            "backlogs": 0,
            "career": "Data Scientist",
            "skills": ["Python", "SQL", "Statistics", "Machine Learning", "Algorithms"],
            "completed": ["CS101", "CS201", "CS401", "CS501"],
            "att": {"CS601": (35, 40), "CS401": (34, 40), "CS603": (17, 20)},  # total 86/100 = 86%
            "marks": {"CS601": (19, 18, 9), "CS401": (18, 18, 9), "CS603": (17, 17, 8)}
        },
        {
            "id": "STU009",
            "name": "Siddharth Nair",
            "email": "sid.nair@campus.edu",
            "dept": "IT",
            "sem": 6,
            "cgpa": 7.8,
            "fees": True,
            "med_cert": False,
            "med_reason": None,
            "backlogs": 0,
            "career": "Cloud Solutions Architect",
            "skills": ["Python", "Docker", "Linux", "Networking"],
            "completed": ["CS101", "CS201", "CS401"],
            "att": {"CS601": (33, 40), "CS401": (32, 40), "CS603": (16, 20)},  # total 81/100 = 81%
            "marks": {"CS601": (16, 17, 8), "CS401": (16, 17, 8), "CS603": (16, 15, 8)}
        },
        {
            "id": "STU010",
            "name": "Tanvi Deshmukh",
            "email": "tanvi.deshmukh@campus.edu",
            "dept": "CSE",
            "sem": 6,
            "cgpa": 8.1,
            "fees": True,
            "med_cert": False,
            "med_reason": None,
            "backlogs": 0,
            "career": "AI / Machine Learning Engineer",
            "skills": ["Python", "Algorithms", "Mathematics", "Machine Learning"],
            "completed": ["CS101", "CS201", "CS501"],
            "att": {"CS601": (30, 40), "CS401": (31, 40), "CS603": (15, 20)},  # total 76/100 = 76%
            "marks": {"CS601": (17, 18, 8), "CS401": (17, 17, 8), "CS603": (15, 16, 8)}
        },
    ]

    for s_info in students_data:
        stu = Student(
            student_id=s_info["id"],
            name=s_info["name"],
            email=s_info["email"],
            department_code=s_info["dept"],
            semester=s_info["sem"],
            cgpa=s_info["cgpa"],
            fees_cleared=s_info["fees"],
            medical_certificate_submitted=s_info["med_cert"],
            medical_reason=s_info["med_reason"],
            active_backlogs=s_info["backlogs"],
            target_career=s_info["career"],
            skills_json=json.dumps(s_info["skills"]),
            completed_courses_json=json.dumps(s_info["completed"])
        )
        db.add(stu)
        db.flush()

        # Add attendance records
        for ccode, (att, tot) in s_info["att"].items():
            db.add(AttendanceRecord(
                student_id=s_info["id"],
                course_code=ccode,
                attended_classes=att,
                total_classes=tot
            ))

        # Add internal mark records
        for ccode, (t1, t2, ass) in s_info["marks"].items():
            tot_int = t1 + t2 + ass
            db.add(InternalMark(
                student_id=s_info["id"],
                course_code=ccode,
                test1_marks=t1,
                test2_marks=t2,
                assignment_marks=ass,
                total_internal=tot_int,
                max_internal=50.0
            ))

    # 5. Production Rules (Configurable Symbolic Rules)
    sample_rules = [
        ProductionRuleModel(
            id="R001",
            name="Standard Examination Clearance",
            category="EXAMINATION",
            priority=10,
            conditions_json=json.dumps({
                "min_attendance": 75.0,
                "min_internal_marks": 20.0,
                "fees_cleared": True,
                "max_backlogs": 2
            }),
            conclusions_json=json.dumps({
                "exam_eligible": True,
                "status": "ELIGIBLE",
                "hall_ticket_status": "APPROVED"
            }),
            explanation="Both statutory attendance (>= 75.0%) and internal assessment (>= 20/50) satisfied with zero fee holds."
        ),
        ProductionRuleModel(
            id="R002",
            name="Medical Condonation Exemption",
            category="EXAMINATION",
            priority=20,
            conditions_json=json.dumps({
                "min_attendance": 65.0,
                "max_attendance": 74.99,
                "medical_certificate_submitted": True,
                "min_internal_marks": 20.0,
                "fees_cleared": True
            }),
            conclusions_json=json.dumps({
                "exam_eligible": True,
                "status": "CONDITIONALLY_ELIGIBLE",
                "hall_ticket_status": "PROVISIONAL_PENDING_DEAN_SIGN"
            }),
            explanation="Attendance within medical condonation bracket (65%-74.9%) with verified medical documentation."
        ),
        ProductionRuleModel(
            id="R003",
            name="Administrative Fee Dues Hold",
            category="EXAMINATION",
            priority=30,
            conditions_json=json.dumps({
                "min_attendance": 75.0,
                "fees_cleared": False
            }),
            conclusions_json=json.dumps({
                "exam_eligible": False,
                "status": "HELD_FOR_FEES",
                "hall_ticket_status": "WITHHELD"
            }),
            explanation="Academic requirements fulfilled, but administrative semester tuition dues are outstanding."
        ),
        ProductionRuleModel(
            id="R004",
            name="Low Attendance Debarment",
            category="EXAMINATION",
            priority=40,
            conditions_json=json.dumps({
                "max_attendance": 64.99
            }),
            conclusions_json=json.dumps({
                "exam_eligible": False,
                "status": "DEBARRED",
                "hall_ticket_status": "REJECTED"
            }),
            explanation="Attendance is critically below the 65% statutory university minimum threshold."
        ),
        ProductionRuleModel(
            id="R005",
            name="Internal Assessment Deficit",
            category="EXAMINATION",
            priority=25,
            conditions_json=json.dumps({
                "min_attendance": 75.0,
                "max_internal_marks": 19.99
            }),
            conclusions_json=json.dumps({
                "exam_eligible": False,
                "status": "INTERNAL_MARKS_SHORTAGE",
                "hall_ticket_status": "WITHHELD_ACADEMIC"
            }),
            explanation="Attendance meets 75%, but total continuous internal assessment is below passing cutoff (20/50)."
        ),
        ProductionRuleModel(
            id="R006",
            name="Tier-1 Campus Placement Clearance",
            category="CAREER",
            priority=10,
            conditions_json=json.dumps({
                "min_cgpa": 7.5,
                "max_backlogs": 0
            }),
            conclusions_json=json.dumps({
                "placement_tier": "TIER_1_ELIGIBLE",
                "placement_status": "APPROVED"
            }),
            explanation="Satisfies primary corporate cutoff (CGPA >= 7.5) with completely clean academic record."
        ),
        ProductionRuleModel(
            id="R007",
            name="General Campus Placement Clearance",
            category="CAREER",
            priority=15,
            conditions_json=json.dumps({
                "min_cgpa": 6.5,
                "max_cgpa": 7.49,
                "max_backlogs": 1
            }),
            conclusions_json=json.dumps({
                "placement_tier": "TIER_2_ELIGIBLE",
                "placement_status": "APPROVED_CONDITIONAL"
            }),
            explanation="Eligible for General Tier-2 corporate recruitment drives."
        ),
    ]
    db.add_all(sample_rules)

    # Initial Audit Log
    db.add(AuditLog(
        actor="System Seeder",
        action="DATABASE_INIT",
        details_json=json.dumps({"info": "Initialized CampusMind AI DB with demonstration university dataset (2026)"})
    ))

    db.commit()
    print("[Database] Successfully initialized and seeded CampusMind AI database with 10 students, 6 courses, 4 faculty!")
