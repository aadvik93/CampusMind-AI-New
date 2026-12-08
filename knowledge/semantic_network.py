"""Semantic Knowledge Network using NetworkX and Interactive Plotly Visualizations.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
from typing import Dict, List, Set, Any, Tuple, Optional
import networkx as nx
import plotly.graph_objects as go
import math


class CampusSemanticNetwork:
    """Represents university entities, ontologies, prerequisites, and skills as a semantic network."""

    def __init__(
        self,
        courses_data: Dict[str, Any],
        careers_data: Dict[str, Any],
        departments_data: Optional[Dict[str, Any]] = None,
        faculty_data: Optional[Dict[str, Any]] = None,
    ):
        self.graph = nx.DiGraph()
        self.courses_data = courses_data
        self.careers_data = careers_data
        self.departments_data = departments_data or {}
        self.faculty_data = faculty_data or {}
        self._build_semantic_graph()

    def _build_semantic_graph(self) -> None:
        """Construct nodes and typed semantic edges."""
        # 1. Department Nodes
        for dcode, ddata in self.departments_data.items():
            node_id = f"Dept:{dcode}"
            self.graph.add_node(
                node_id,
                entity_type="Department",
                label=ddata.get("name", dcode),
                code=dcode,
                building=ddata.get("building", ""),
                head=ddata.get("head", ""),
            )

        # 2. Faculty Nodes
        for fid, fdata in self.faculty_data.items():
            node_id = f"Faculty:{fid}"
            self.graph.add_node(
                node_id,
                entity_type="Faculty",
                label=fdata.get("name", fid),
                designation=fdata.get("designation", ""),
                email=fdata.get("email", ""),
                office=fdata.get("office", ""),
            )
            dept_node = f"Dept:{fdata.get('department_code')}"
            if dept_node in self.graph:
                self.graph.add_edge(node_id, dept_node, relation="BELONGS_TO")

        # 3. Course Nodes
        for code, cdata in self.courses_data.items():
            node_id = f"Course:{code}"
            self.graph.add_node(
                node_id,
                entity_type="Course",
                code=code,
                label=f"{code}: {cdata['name']}",
                credits=cdata.get("credits", 4),
                semester=cdata.get("semester", 1),
            )

            # Department edge
            dept_code = cdata.get("department", "CSE")
            dept_node = f"Dept:{dept_code}"
            if dept_node in self.graph:
                self.graph.add_edge(node_id, dept_node, relation="OFFERED_BY")

            # Faculty edge (Taught By)
            fac_id = cdata.get("faculty_id")
            if fac_id:
                fac_node = f"Faculty:{fac_id}"
                if fac_node in self.graph:
                    self.graph.add_edge(node_id, fac_node, relation="TAUGHT_BY")

            # Prerequisite edges
            for prereq in cdata.get("prerequisites", []):
                prereq_node = f"Course:{prereq}"
                self.graph.add_edge(prereq_node, node_id, relation="PREREQUISITE_FOR")

        # 4. Career and Skill Nodes
        for career_name, cardata in self.careers_data.items():
            career_node = f"Career:{career_name}"
            self.graph.add_node(
                career_node,
                entity_type="Career",
                label=career_name,
                min_cgpa=cardata.get("minimum_cgpa", 7.0),
                description=cardata.get("description", ""),
            )

            for skill in cardata.get("required_skills", []):
                skill_node = f"Skill:{skill}"
                self.graph.add_node(skill_node, entity_type="Skill", label=skill)
                self.graph.add_edge(career_node, skill_node, relation="REQUIRES_SKILL")

            for rec_course in cardata.get("recommended_courses", []):
                rec_node = f"Course:{rec_course}"
                if rec_node in self.graph:
                    self.graph.add_edge(career_node, rec_node, relation="RECOMMENDS_COURSE")

        # 5. Course -> Skill Mapping (Courses that impart skills)
        course_skill_map = {
            "CS101": ["Programming Logic", "C/Python"],
            "CS201": ["Data Structures", "Algorithms", "Problem Solving"],
            "CS401": ["SQL", "Relational Databases", "Data Analysis"],
            "CS501": ["Statistics", "Discrete Math", "Probability"],
            "CS601": ["Machine Learning", "Deep Learning", "Knowledge Representation", "Python"],
            "CS603": ["Computer Networks", "Cybersecurity", "Protocols"],
        }
        for ccode, skills in course_skill_map.items():
            c_node = f"Course:{ccode}"
            if c_node in self.graph:
                for s in skills:
                    s_node = f"Skill:{s}"
                    self.graph.add_node(s_node, entity_type="Skill", label=s)
                    self.graph.add_edge(c_node, s_node, relation="TEACHES_SKILL")

    def check_prerequisites(self, target_course: str, completed_courses: List[str]) -> Dict[str, Any]:
        """Examine whether completed courses satisfy all direct and transitive prerequisites."""
        if target_course not in self.courses_data:
            return {
                "valid_course": False,
                "satisfied": False,
                "missing_prerequisites": [],
                "reason": f"Course code '{target_course}' does not exist in the curriculum catalog."
            }

        # Transitive ancestors using subgraph of PREREQUISITE_FOR
        prereq_subgraph = nx.DiGraph()
        for u, v, d in self.graph.edges(data=True):
            if d.get("relation") == "PREREQUISITE_FOR":
                u_code = u.replace("Course:", "")
                v_code = v.replace("Course:", "")
                prereq_subgraph.add_edge(u_code, v_code)

        direct_prereqs = self.courses_data[target_course].get("prerequisites", [])

        if target_course in prereq_subgraph:
            all_ancestors = list(nx.ancestors(prereq_subgraph, target_course))
        else:
            all_ancestors = direct_prereqs[:]

        completed_set = set(completed_courses)
        missing_all = [p for p in all_ancestors if p not in completed_set]
        missing_direct = [p for p in direct_prereqs if p not in completed_set]

        satisfied = (len(missing_all) == 0)

        return {
            "valid_course": True,
            "target_course": target_course,
            "course_name": self.courses_data[target_course]["name"],
            "satisfied": satisfied,
            "direct_prerequisites": direct_prereqs,
            "missing_prerequisites": missing_all,
            "missing_direct": missing_direct,
            "completed_prerequisites": [p for p in all_ancestors if p in completed_set],
            "all_prerequisites": all_ancestors,
        }

    def analyze_career_path(self, career_title: str, student_skills: List[str], student_completed: List[str]) -> Dict[str, Any]:
        """Analyze student preparedness for a career: calculate match score, missing skills, and recommended courses."""
        career_key = None
        for key in self.careers_data.keys():
            if key.lower() == career_title.lower() or career_title.lower() in key.lower():
                career_key = key
                break

        if not career_key:
            return {"found": False, "message": f"Career profile '{career_title}' not found in registry."}

        cdata = self.careers_data[career_key]
        required_skills = set(cdata.get("required_skills", []))
        current_skills = set(student_skills)

        acquired_skills = list(required_skills.intersection(current_skills))
        missing_skills = list(required_skills.difference(current_skills))

        # Recommended courses to bridge gap
        recommended_courses = []
        for course_code in cdata.get("recommended_courses", []):
            if course_code not in student_completed and course_code in self.courses_data:
                recommended_courses.append({
                    "code": course_code,
                    "name": self.courses_data[course_code]["name"],
                    "credits": self.courses_data[course_code]["credits"],
                    "semester": self.courses_data[course_code]["semester"],
                })

        match_score = (len(acquired_skills) / len(required_skills) * 100) if required_skills else 100.0

        return {
            "found": True,
            "career": career_key,
            "description": cdata.get("description", ""),
            "minimum_cgpa": cdata.get("minimum_cgpa", 7.0),
            "required_skills": list(required_skills),
            "acquired_skills": acquired_skills,
            "missing_skills": missing_skills,
            "match_percentage": round(match_score, 1),
            "recommended_courses": recommended_courses,
            "certifications": cdata.get("certifications", []),
        }

    # -------------------------------------------------------------
    # INTERACTIVE PLOTLY GRAPH VISUALIZER
    # -------------------------------------------------------------
    def generate_plotly_network(
        self,
        filter_type: Optional[str] = None,
        filter_relation: Optional[str] = None,
        search_query: Optional[str] = None
    ) -> go.Figure:
        """Create an interactive Plotly 2D Network visualization with color-coded node entities and tooltips."""
        # Filter subgraph
        sub_nodes = []
        for n, d in self.graph.nodes(data=True):
            if filter_type and filter_type != "ALL" and d.get("entity_type") != filter_type:
                continue
            if search_query and search_query.lower() not in d.get("label", "").lower():
                continue
            sub_nodes.append(n)

        sub_g = self.graph.subgraph(sub_nodes).copy()

        # If empty, return placeholder
        if len(sub_g.nodes()) == 0:
            fig = go.Figure()
            fig.add_annotation(text="No matching entities found for the selected filter.", showarrow=False, font=dict(size=14, color="white"))
            fig.update_layout(template="plotly_dark", height=500)
            return fig

        pos = nx.spring_layout(sub_g, seed=42, k=1.4)

        # Build Edge Traces
        edge_x = []
        edge_y = []
        edge_text = []

        for u, v, d in sub_g.edges(data=True):
            if filter_relation and filter_relation != "ALL" and d.get("relation") != filter_relation:
                continue
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
            edge_text.append(f"{u} ➔ {d.get('relation')} ➔ {v}")

        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=1.5, color="rgba(100, 116, 139, 0.45)"),
            hoverinfo="none",
            mode="lines"
        )

        # Build Node Traces by Entity Type
        color_map = {
            "Department": "#10B981",  # Emerald Green
            "Faculty": "#8B5CF6",     # Purple
            "Course": "#0284C7",      # Sky Blue
            "Skill": "#F59E0B",       # Amber
            "Career": "#EF4444",      # Rose Red
        }

        node_x = []
        node_y = []
        node_colors = []
        node_text = []
        node_hover = []

        for node, d in sub_g.nodes(data=True):
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            etype = d.get("entity_type", "Other")
            node_colors.append(color_map.get(etype, "#64748B"))
            lbl = d.get("label", node)
            node_text.append(lbl.split(":")[0] if ":" in lbl else lbl[:12])

            hover_lines = [f"<b>{lbl}</b>", f"Type: {etype}"]
            for k, val in d.items():
                if k not in ["entity_type", "label"]:
                    hover_lines.append(f"{k.capitalize()}: {val}")
            node_hover.append("<br>".join(hover_lines))

        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode="markers+text",
            hoverinfo="text",
            text=node_text,
            textposition="top center",
            textfont=dict(size=10, color="#0F172A"),
            hovertext=node_hover,
            marker=dict(
                size=24,
                color=node_colors,
                line=dict(width=2, color="#FFFFFF"),
                opacity=0.95
            )
        )

        fig = go.Figure(
            data=[edge_trace, node_trace],
            layout=go.Layout(
                title=dict(
                    text="Campus Knowledge Graph (Semantic Network)",
                    font=dict(size=16, color="#1E3A8A")
                ),
                showlegend=False,
                hovermode="closest",
                margin=dict(b=20, l=20, r=20, t=50),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                height=560
            )
        )
        return fig
