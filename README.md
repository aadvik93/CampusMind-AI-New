# CampusMind AI
### Multi-Agent Intelligent Campus Assistant Using Symbolic AI and Knowledge Representation
**University Course:** Symbolic AI and Knowledge Representation (R1UC548B) – 2026  
**Tagline:** *"Your Intelligent Campus. One Unified Assistant."*

---

## 📌 1. Project Overview & Academic Objective

**CampusMind AI** is an enterprise-grade academic decision-support platform designed to demonstrate that **Symbolic Artificial Intelligence**, **Knowledge Representation**, and **Formal Inference Engines** provide explainable, auditable, and hallucination-free reasoning for critical university operations.

Unlike black-box generative models that give probabilistic guesses, CampusMind AI derives every conclusion—such as semester examination eligibility, hall ticket clearance, prerequisite fulfillment, and attendance recovery targets—from deterministic production rules, forward chaining, backward chaining, and semantic network graphs.

---

## 🏗️ 2. Core Architecture

```mermaid
flowchart TD
    Student(["Student Natural Language Query"]) --> Coord["Coordinator Agent\n(Intent Parser, Task Dispatcher & Synthesizer)"]
    
    subgraph MultiAgentLayer ["Multi-Agent Collaboration Fleet"]
        Coord -->|"Deficit Equations & Simulations"| AttAg["Attendance Agent"]
        Coord -->|"Ordinance Verification & Rules"| ExamAg["Examination Agent"]
        Coord -->|"Curriculum Graph & Prerequisites"| AcadAg["Academic Agent"]
        Coord -->|"Placement Tiers & Skill Gaps"| CarAg["Career Agent"]
    end
    
    subgraph KnowledgeLayer ["Knowledge Representation & Inference Engine"]
        KB[("SQLite Database + Knowledge Base\n(Students, Courses, Faculty, Rules)")]
        RE["Production Rule Engine\n• Forward Chaining (Data-Driven)\n• Backward Chaining (Goal-Driven)"]
        SN["Semantic Knowledge Graph\n(NetworkX Directed Acyclic Graph)"]
    end

    AttAg <--> KB
    ExamAg <--> RE
    ExamAg <--> KB
    AcadAg <--> SN
    AcadAg <--> KB
    CarAg <--> RE
    CarAg <--> SN
    CarAg <--> KB
    
    AttAg --> Synthesizer["Coordinator Aggregator & Explainer"]
    ExamAg --> Synthesizer
    AcadAg --> Synthesizer
    CarAg --> Synthesizer
    
    Synthesizer --> Output["Explainable Collegiate Answer\n• Transparent Verdict + Hall Ticket Status\n• Applied Rule IDs & Consequence Logs\n• Step-by-Step Logic & Math Derivations\n• Clear Actionable Student Guidance"]
```

---

## 🤖 3. Multi-Agent Fleet Specifications

1. **Coordinator Agent (`agents/coordinator_agent.py`)**:
   - Parses natural-language student intent using local rule-based matching.
   - Dispatches sub-tasks to specialized agents.
   - Synthesizes findings into unified collegiate verdicts.
   - Logs complete inter-agent message buses.

2. **Attendance Agent (`agents/attendance_agent.py`)**:
   - Calculates aggregate and subject-level attendance percentages.
   - Implements the exact recovery formula:
     $$\frac{x + n}{y + n} \ge \text{target} \implies n = \left\lceil \frac{\text{target} \cdot y - x}{1 - \text{target}} \right\rceil$$
     Where $x$ is attended classes, $y$ is total classes, and $n$ is consecutive required classes.
   - Provides an interactive **What-If Attendance Simulator**.

3. **Examination Agent (`agents/examination_agent.py`)**:
   - Evaluates multi-criteria university regulations (attendance threshold, continuous internal assessment minimum 20/50, fee clearance, backlogs).
   - Returns `UNKNOWN` with missing evidence lists if required facts are unavailable rather than fabricating answers.
   - Employs **Forward Chaining** for status and **Backward Chaining** for goal proofs.

4. **Academic Agent (`agents/academic_agent.py`)**:
   - Traverses the **NetworkX** semantic curriculum network.
   - Computes both direct and transitive prerequisite satisfaction (`nx.ancestors`).
   - Retrieves syllabus modules, credits, and faculty directory records.

5. **Career Agent (`agents/career_agent.py`)**:
   - Evaluates campus placement drive tiers (Tier-1 vs Tier-2 vs Remedial).
   - Performs graph-based skill gap matching against career profiles.
   - Recommends electives and generates tailored learning roadmaps.

---

## 🔬 4. Knowledge Representation & Inference Engines

### A. Declarative & Relational Knowledge (SQLite + SQLAlchemy)
- **10+ Student Profiles**: Names, IDs, departments, semesters, CGPAs, fee statuses, medical records, attendance logs, and internal marks.
- **6+ Courses & Syllabus Modules**: Codes, credits, semester, prerequisites, faculty assignments.
- **4 Faculty Members & 3 Departments**: Computer Science, Information Technology, Mathematics.
- **Production Rules**: Configurable in database and JSON (`data/rules.json`).

### B. Semantic Network (NetworkX + Plotly)
Directed graph containing typed nodes and semantic edges:
- `Course ➔ PREREQUISITE_FOR ➔ Course`
- `Course ➔ OFFERED_BY ➔ Department`
- `Course ➔ TAUGHT_BY ➔ Faculty`
- `Course ➔ TEACHES_SKILL ➔ Skill`
- `Career ➔ REQUIRES_SKILL ➔ Skill`
- `Career ➔ RECOMMENDS_COURSE ➔ Course`

### C. Forward Chaining (Data-Driven Inference)
Starts with known working memory facts and repeatedly matches rule antecedents until reaching a fixpoint. Includes cycle detection, priority sorting, and duplicate inference prevention.

### D. Backward Chaining (Goal-Driven Reasoning)
Starts with a target hypothesis (e.g., `exam_eligible == True`) and works backward through rules to build an **AND/OR Proof Tree**, identifying verified facts or pinpointing missing evidence.

---

## 💻 5. User Interface (Streamlit + Plotly Dark SaaS Dashboard)

CampusMind AI features 10 dedicated pages:
1. 📊 **Dashboard**: Enrolled student count, average attendance, active rules, attendance distributions, and audit trails.
2. 🤖 **AI Campus Assistant**: Natural language query chat, quick presets, agent dispatch trails, and explainable AI panels.
3. 📈 **Attendance Center**: Aggregate metrics, subject shortfalls, gauge charts, and the interactive **What-If Simulator**.
4. 📋 **Examination Eligibility**: Verdict cards, statutory checklist, forward chaining traces, and backward chaining proof trees.
5. 📚 **Academic Information**: Course catalog, syllabus outlines, prerequisite checkers, and faculty directory.
6. 💼 **Career Guidance**: Placement tiers, skill match percentages, skill gap alerts, and learning roadmaps.
7. 🕸️ **Knowledge Graph Explorer**: Interactive Plotly semantic network with entity filters and search.
8. 🕹️ **Agent Control Center**: Live fleet status badges, task assignments, and message logs.
9. 🔬 **Reasoning Explorer**: Direct runner for forward chaining and goal-driven backward chaining.
10. 🛡️ **Admin Panel**: Role-based access control (`campusmind_admin_2026`) for managing records, rules, and audit logs.

---

## 🚀 6. How to Run CampusMind AI

### A. Run the Interactive Web Application
```bash
streamlit run app.py
```
*Access the interface at `http://localhost:8501`.*

### B. Run the FastAPI REST Backend
```bash
uvicorn api.main:app --reload --port 8000
```
*Interactive Swagger API documentation: `http://localhost:8000/docs`.*

### C. Run the Automated Test Suite (21 Test Cases)
```bash
python3 -m pytest tests/ -v
```
*(All 21 unit & integration tests pass with 100% verification).*

---

## 👥 7. Team Allocation for Course Submission

| Team Member | Academic Project Role | Key Code Modules | Viva Talking Points |
| :--- | :--- | :--- | :--- |
| **Student 1** | **System Architect & Lead** | `agents/coordinator_agent.py`, `app.py`, `api/main.py` | Multi-agent coordination, intent classification, Streamlit & FastAPI |
| **Student 2** | **Knowledge Engineer & Graph Specialist** | `knowledge/semantic_network.py`, `data/courses.json` | NetworkX DAGs, ancestor algorithms, typed semantic edges, Plotly |
| **Student 3** | **Inference Engine & Regulations Officer** | `knowledge/rule_engine.py`, `agents/examination_agent.py`, `agents/attendance_agent.py` | Forward chaining, backward chaining proof trees, exact recovery formula |
| **Student 4** | **Database Architect & QA Lead** | `database/models.py`, `database/db.py`, `tests/*.py` | SQLAlchemy SQLite persistence, seeder, test suite, audit logs |

---

## ⚖️ Demonstration Notice
*All student names, registration numbers, faculty records, and academic data in this system are fictional demonstration artifacts generated strictly for academic coursework verification in Symbolic AI (R1UC548B).*
