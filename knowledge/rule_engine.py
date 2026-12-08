"""Symbolic Production Rule System with Forward and Backward Chaining Inference Engines.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
from typing import Dict, Any, List, Optional, Tuple, Set
from dataclasses import dataclass, field
import json


@dataclass
class Fact:
    """Represents an atomic knowledge fact in working memory."""
    name: str
    value: Any


@dataclass
class RuleEvaluationTrace:
    """Detailed record of an evaluated rule condition for explainability."""
    rule_id: str
    rule_name: str
    category: str
    priority: int
    matched: bool
    conditions_evaluated: Dict[str, Any]
    conclusion: Dict[str, Any]
    reason: str


@dataclass
class BackwardChainingNode:
    """Represents a node in the backward chaining proof tree (AND/OR tree)."""
    goal_key: str
    target_value: Any
    proved: Optional[bool] = None  # True, False, or None (Unknown)
    rule_id: Optional[str] = None
    rule_name: Optional[str] = None
    sub_goals: List["BackwardChainingNode"] = field(default_factory=list)
    fact_value: Any = None
    explanation: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "goal": f"{self.goal_key} == {self.target_value}",
            "status": "PROVED" if self.proved is True else ("DISPROVED" if self.proved is False else "UNKNOWN/MISSING"),
            "fact_value": self.fact_value,
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "explanation": self.explanation,
            "sub_goals": [g.to_dict() for g in self.sub_goals],
        }


class Rule:
    """Declarative production rule: IF <conditions> THEN <conclusions>."""

    def __init__(self, raw: Dict[str, Any]):
        self.id = raw.get("id", "R_UNKNOWN")
        self.name = raw.get("name", "")
        self.category = raw.get("category", "GENERAL")
        self.priority = int(raw.get("priority", 100))
        self.conditions = raw.get("conditions", raw.get("condition", {}))
        self.conclusions = raw.get("conclusions", raw.get("conclusion", {}))
        self.explanation = raw.get("explanation", raw.get("reason", ""))
        self.description = raw.get("description", self.explanation)

    def evaluate(self, working_memory: Dict[str, Any]) -> Tuple[bool, Dict[str, str], List[str]]:
        """Evaluate rule conditions against working memory facts.
        Returns: (is_satisfied, condition_logs, missing_facts)
        """
        logs = {}
        satisfied = True
        missing_facts = []

        for key, expected in self.conditions.items():
            if key == "min_attendance":
                if "attendance_percentage" not in working_memory:
                    missing_facts.append("attendance_percentage")
                    satisfied = False
                    logs["attendance >= " + str(expected)] = "MISSING_DATA"
                else:
                    actual = float(working_memory["attendance_percentage"])
                    cond_met = actual >= float(expected)
                    logs[f"attendance ({actual:.1f}%) >= {expected}%"] = "MET" if cond_met else f"FAILED (Deficit: {expected - actual:.1f}%)"
                    if not cond_met:
                        satisfied = False

            elif key == "max_attendance":
                if "attendance_percentage" not in working_memory:
                    missing_facts.append("attendance_percentage")
                    satisfied = False
                    logs["attendance <= " + str(expected)] = "MISSING_DATA"
                else:
                    actual = float(working_memory["attendance_percentage"])
                    cond_met = actual <= float(expected)
                    logs[f"attendance ({actual:.1f}%) <= {expected}%"] = "MET" if cond_met else "FAILED"
                    if not cond_met:
                        satisfied = False

            elif key == "min_internal_marks":
                if "internal_marks" not in working_memory:
                    missing_facts.append("internal_marks")
                    satisfied = False
                    logs[f"internal_marks >= {expected}"] = "MISSING_DATA"
                else:
                    actual = float(working_memory["internal_marks"])
                    cond_met = actual >= float(expected)
                    logs[f"internal marks ({actual:.1f}) >= {expected}"] = "MET" if cond_met else f"FAILED (Shortfall: {expected - actual:.1f})"
                    if not cond_met:
                        satisfied = False

            elif key == "max_internal_marks":
                if "internal_marks" not in working_memory:
                    missing_facts.append("internal_marks")
                    satisfied = False
                    logs[f"internal_marks <= {expected}"] = "MISSING_DATA"
                else:
                    actual = float(working_memory["internal_marks"])
                    cond_met = actual <= float(expected)
                    logs[f"internal marks ({actual:.1f}) <= {expected}"] = "MET" if cond_met else "FAILED"
                    if not cond_met:
                        satisfied = False

            elif key == "medical_certificate_submitted":
                if "medical_certificate_submitted" not in working_memory:
                    missing_facts.append("medical_certificate_submitted")
                    satisfied = False
                    logs["medical_certificate_submitted"] = "MISSING_DATA"
                else:
                    actual = bool(working_memory["medical_certificate_submitted"])
                    cond_met = (actual == bool(expected))
                    logs[f"medical cert ({actual}) == {expected}"] = "MET" if cond_met else "FAILED"
                    if not cond_met:
                        satisfied = False

            elif key == "fees_cleared":
                if "fees_cleared" not in working_memory:
                    missing_facts.append("fees_cleared")
                    satisfied = False
                    logs["fees_cleared"] = "MISSING_DATA"
                else:
                    actual = bool(working_memory["fees_cleared"])
                    cond_met = (actual == bool(expected))
                    logs[f"fee clearance ({actual}) == {expected}"] = "MET" if cond_met else "FAILED"
                    if not cond_met:
                        satisfied = False

            elif key == "max_backlogs":
                if "active_backlogs" not in working_memory:
                    missing_facts.append("active_backlogs")
                    satisfied = False
                    logs["active_backlogs"] = "MISSING_DATA"
                else:
                    actual = int(working_memory["active_backlogs"])
                    cond_met = actual <= int(expected)
                    logs[f"backlogs ({actual}) <= {expected}"] = "MET" if cond_met else "FAILED"
                    if not cond_met:
                        satisfied = False

            elif key == "min_cgpa":
                if "cgpa" not in working_memory:
                    missing_facts.append("cgpa")
                    satisfied = False
                    logs["cgpa >= " + str(expected)] = "MISSING_DATA"
                else:
                    actual = float(working_memory["cgpa"])
                    cond_met = actual >= float(expected)
                    logs[f"cgpa ({actual:.2f}) >= {expected}"] = "MET" if cond_met else "FAILED"
                    if not cond_met:
                        satisfied = False

            elif key == "max_cgpa":
                if "cgpa" not in working_memory:
                    missing_facts.append("cgpa")
                    satisfied = False
                    logs["cgpa <= " + str(expected)] = "MISSING_DATA"
                else:
                    actual = float(working_memory["cgpa"])
                    cond_met = actual <= float(expected)
                    logs[f"cgpa ({actual:.2f}) <= {expected}"] = "MET" if cond_met else "FAILED"
                    if not cond_met:
                        satisfied = False

            else:
                if key not in working_memory:
                    missing_facts.append(key)
                    satisfied = False
                    logs[f"{key} == {expected}"] = "MISSING_DATA"
                else:
                    actual = working_memory[key]
                    cond_met = (actual == expected)
                    logs[f"{key} ({actual}) == {expected}"] = "MET" if cond_met else "FAILED"
                    if not cond_met:
                        satisfied = False

        return satisfied, logs, missing_facts


class RuleEngine:
    """Production Rule Inference Engine supporting Forward and Backward Chaining."""

    def __init__(self, raw_rules: List[Dict[str, Any]]):
        self.rules: List[Rule] = [Rule(r) for r in raw_rules]
        self.rules.sort(key=lambda r: r.priority)

    # -------------------------------------------------------------
    # FORWARD CHAINING INFERENCE
    # -------------------------------------------------------------
    def forward_chain(self, initial_facts: Dict[str, Any], category: Optional[str] = None) -> Dict[str, Any]:
        """Repeatedly apply matching production rules until a fixpoint is reached.
        Includes cycle prevention, duplicate inference prevention, and explanation logging.
        """
        working_memory = dict(initial_facts)
        inferred_facts: Dict[str, Any] = {}
        fired_rules: List[Rule] = []
        traces: List[RuleEvaluationTrace] = []
        rules_fired_ids: Set[str] = set()

        iteration = 0
        max_iterations = 20  # Guard against infinite loops

        applicable_rules = [r for r in self.rules if category is None or r.category == category]

        while iteration < max_iterations:
            iteration += 1
            new_rule_fired = False

            for rule in applicable_rules:
                if rule.id in rules_fired_ids:
                    continue  # Duplicate inference prevention

                satisfied, condition_logs, missing_facts = rule.evaluate(working_memory)

                trace = RuleEvaluationTrace(
                    rule_id=rule.id,
                    rule_name=rule.name,
                    category=rule.category,
                    priority=rule.priority,
                    matched=satisfied,
                    conditions_evaluated=condition_logs,
                    conclusion=rule.conclusions,
                    reason=rule.explanation,
                )
                traces.append(trace)

                if satisfied:
                    fired_rules.append(rule)
                    rules_fired_ids.add(rule.id)
                    new_rule_fired = True

                    # Assert conclusions into working memory
                    for k, v in rule.conclusions.items():
                        working_memory[k] = v
                        inferred_facts[k] = v

                    # For examination decisions, primary status determines outcome
                    if category == "EXAMINATION":
                        break

            if not new_rule_fired or category == "EXAMINATION":
                break

        primary_rule = fired_rules[0] if fired_rules else None

        return {
            "mode": "FORWARD_CHAINING",
            "initial_facts": initial_facts,
            "final_working_memory": working_memory,
            "inferred_facts": inferred_facts,
            "fired_rules_count": len(fired_rules),
            "primary_rule": {
                "id": primary_rule.id,
                "name": primary_rule.name,
                "conclusions": primary_rule.conclusions,
                "explanation": primary_rule.explanation,
            } if primary_rule else None,
            "conclusion": primary_rule.conclusions if primary_rule else {"status": "NO_RULE_MATCHED"},
            "explanation": primary_rule.explanation if primary_rule else "No applicable university ordinance matched current student facts.",
            "traces": [
                {
                    "rule_id": t.rule_id,
                    "rule_name": t.rule_name,
                    "category": t.category,
                    "matched": t.matched,
                    "conditions": t.conditions_evaluated,
                    "conclusion": t.conclusion,
                    "reason": t.reason,
                }
                for t in traces
            ]
        }

    # Backward-compatible wrapper for agents expecting .evaluate()
    def evaluate(self, facts: Dict[str, Any], category: Optional[str] = None) -> Dict[str, Any]:
        result = self.forward_chain(facts, category=category)
        return {
            "facts_used": facts,
            "fired": result["fired_rules_count"] > 0,
            "primary_rule": {
                "id": result["primary_rule"]["id"],
                "name": result["primary_rule"]["name"],
                "description": result["primary_rule"]["name"],
                "conclusion": result["primary_rule"]["conclusions"],
                "reason": result["primary_rule"]["explanation"],
            } if result["primary_rule"] else None,
            "conclusion": result["conclusion"],
            "explanation": result["explanation"],
            "evaluation_traces": result["traces"],
        }

    # -------------------------------------------------------------
    # BACKWARD CHAINING INFERENCE (Goal-Driven Reasoning)
    # -------------------------------------------------------------
    def backward_chain(
        self,
        goal_key: str,
        target_value: Any,
        facts: Dict[str, Any],
        visited_goals: Optional[Set[str]] = None
    ) -> BackwardChainingNode:
        """Goal-driven backward chaining inference.
        Recursively verifies if target goal can be proven from facts or inferred via rules.
        Handles missing evidence (returns UNKNOWN), cyclic dependencies, and produces proof tree.
        """
        if visited_goals is None:
            visited_goals = set()

        goal_signature = f"{goal_key}::{target_value}"
        node = BackwardChainingNode(goal_key=goal_key, target_value=target_value, proved=None)

        # 1. Cycle detection
        if goal_signature in visited_goals:
            node.proved = False
            node.explanation = f"Cycle detected in rule dependency graph for goal '{goal_key}'."
            return node

        visited_goals.add(goal_signature)

        # 2. Base Case: Goal is already a known fact in working memory
        if goal_key in facts:
            actual = facts[goal_key]
            node.fact_value = actual
            if actual == target_value:
                node.proved = True
                node.explanation = f"Fact verified directly in student records: {goal_key} = {actual}."
            else:
                node.proved = False
                node.explanation = f"Fact mismatch: {goal_key} is {actual}, required {target_value}."
            return node

        # 3. Recursive Step: Find rules that conclude this goal
        candidate_rules = []
        for r in self.rules:
            if goal_key in r.conclusions and r.conclusions[goal_key] == target_value:
                candidate_rules.append(r)

        if not candidate_rules:
            # Fact is not in working memory and no rule can derive it
            node.proved = None  # UNKNOWN
            node.explanation = f"Missing fact: '{goal_key}' is unknown in database and has no derivation rules."
            return node

        # Try to prove using candidate rules (OR relationship between rules)
        for rule in candidate_rules:
            node.rule_id = rule.id
            node.rule_name = rule.name
            rule_all_satisfied = True
            missing_any = False

            # Check all antecedents of the rule (AND relationship between conditions)
            sub_nodes = []
            for cond_k, cond_v in rule.conditions.items():
                # Direct check on numeric/boolean bounds if directly in facts
                if cond_k == "min_attendance":
                    att_val = facts.get("attendance_percentage")
                    sub = BackwardChainingNode(goal_key="attendance_percentage", target_value=f">={cond_v}", fact_value=att_val)
                    if att_val is None:
                        sub.proved = None
                        sub.explanation = "Attendance percentage is unknown in working memory."
                        missing_any = True
                    elif att_val >= cond_v:
                        sub.proved = True
                        sub.explanation = f"Attendance {att_val:.1f}% satisfies >= {cond_v}% threshold."
                    else:
                        sub.proved = False
                        sub.explanation = f"Attendance {att_val:.1f}% fails >= {cond_v}% threshold."
                    sub_nodes.append(sub)
                    if sub.proved is not True:
                        rule_all_satisfied = False

                elif cond_k == "max_attendance":
                    att_val = facts.get("attendance_percentage")
                    sub = BackwardChainingNode(goal_key="attendance_percentage", target_value=f"<={cond_v}", fact_value=att_val)
                    if att_val is None:
                        sub.proved = None
                        sub.explanation = "Attendance percentage is unknown in working memory."
                        missing_any = True
                    elif att_val <= cond_v:
                        sub.proved = True
                        sub.explanation = f"Attendance {att_val:.1f}% satisfies <= {cond_v}% threshold."
                    else:
                        sub.proved = False
                        sub.explanation = f"Attendance {att_val:.1f}% exceeds <= {cond_v}% threshold."
                    sub_nodes.append(sub)
                    if sub.proved is not True:
                        rule_all_satisfied = False

                elif cond_k == "max_backlogs":
                    bl_val = facts.get("active_backlogs")
                    sub = BackwardChainingNode(goal_key="active_backlogs", target_value=f"<={cond_v}", fact_value=bl_val)
                    if bl_val is None:
                        sub.proved = None
                        sub.explanation = "Active backlogs count is unknown."
                        missing_any = True
                    elif bl_val <= cond_v:
                        sub.proved = True
                        sub.explanation = f"Backlogs {bl_val} satisfies <= {cond_v} limit."
                    else:
                        sub.proved = False
                        sub.explanation = f"Backlogs {bl_val} exceeds <= {cond_v} limit."
                    sub_nodes.append(sub)
                    if sub.proved is not True:
                        rule_all_satisfied = False

                elif cond_k == "min_internal_marks":
                    im_val = facts.get("internal_marks")
                    sub = BackwardChainingNode(goal_key="internal_marks", target_value=f">={cond_v}", fact_value=im_val)
                    if im_val is None:
                        sub.proved = None
                        sub.explanation = "Internal assessment mark is unknown."
                        missing_any = True
                    elif im_val >= cond_v:
                        sub.proved = True
                        sub.explanation = f"Internal mark {im_val:.1f} satisfies >= {cond_v} cutoff."
                    else:
                        sub.proved = False
                        sub.explanation = f"Internal mark {im_val:.1f} fails >= {cond_v} cutoff."
                    sub_nodes.append(sub)
                    if sub.proved is not True:
                        rule_all_satisfied = False

                elif cond_k == "fees_cleared":
                    fees_val = facts.get("fees_cleared")
                    sub = BackwardChainingNode(goal_key="fees_cleared", target_value=cond_v, fact_value=fees_val)
                    if fees_val is None:
                        sub.proved = None
                        sub.explanation = "Fee clearance status is unknown."
                        missing_any = True
                    elif fees_val == cond_v:
                        sub.proved = True
                        sub.explanation = f"Fee status matches required: {fees_val}."
                    else:
                        sub.proved = False
                        sub.explanation = f"Fee dues are outstanding (fees_cleared = {fees_val})."
                    sub_nodes.append(sub)
                    if sub.proved is not True:
                        rule_all_satisfied = False

                elif cond_k == "medical_certificate_submitted":
                    med_val = facts.get("medical_certificate_submitted")
                    sub = BackwardChainingNode(goal_key="medical_certificate_submitted", target_value=cond_v, fact_value=med_val)
                    if med_val is None:
                        sub.proved = None
                        sub.explanation = "Medical certificate submission record is unknown."
                        missing_any = True
                    elif med_val == cond_v:
                        sub.proved = True
                        sub.explanation = f"Medical certificate submission: {med_val}."
                    else:
                        sub.proved = False
                        sub.explanation = f"Medical certificate was not submitted ({med_val})."
                    sub_nodes.append(sub)
                    if sub.proved is not True:
                        rule_all_satisfied = False

                else:
                    # Recursive goal proof
                    sub = self.backward_chain(cond_k, cond_v, facts, set(visited_goals))
                    sub_nodes.append(sub)
                    if sub.proved is not True:
                        rule_all_satisfied = False
                        if sub.proved is None:
                            missing_any = True

            node.sub_goals = sub_nodes
            if rule_all_satisfied:
                node.proved = True
                node.explanation = f"Proved via Rule {rule.id} ({rule.name}): All antecedents successfully satisfied."
                return node
            elif missing_any:
                node.proved = None
                node.explanation = f"Cannot prove or disprove via Rule {rule.id} due to missing/unknown facts."

        if node.proved is None:
            node.proved = False if not any(s.proved is None for s in node.sub_goals) else None
            node.explanation = "Failed to prove goal: Antecedents for candidate rules could not be established."

        return node
