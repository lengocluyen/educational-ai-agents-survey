"""Read the public survey codes and check their consistency across files."""

import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
PURPOSES = ("instruction", "assessment", "sequencing", "teaching", "reflection",
            "simulation", "infrastructure")
MECHANISMS = ("document_retrieval", "knowledge_graph", "ontology_semantic_web",
              "learner_model", "competency_outcome")
OUTCOMES = ("technical_output", "perceptions_usability", "assisted_task_performance",
            "human_learning", "teacher_workflow")
FEATURES = ("dialogue", "retrieval", "structured_domain_knowledge", "learner_state",
            "planning", "external_tool_use", "multi_agent_coordination")
CODES = ("yes", "no", "not_documented", "unclear")
CRITERIA = ("objective", "criteria", "competency", "undocumented", "unclear")
TESTS = ("none", "representation", "output", "fidelity", "comparison")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
        if any(None in r or None in r.values() for r in rows):
            raise ValueError(f"{path}: inconsistent CSV columns")
        return rows


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def indexed(records, label, key="study_id", expected=None):
    rows = {}
    for record in records:
        name = record[key]
        if not name or name in rows:
            raise ValueError(f"{label}: missing or duplicate {key} {name!r}")
        rows[name] = record
    if expected is not None and rows.keys() != expected:
        raise ValueError(f"{label}: inconsistent {key} set {sorted(rows.keys() ^ expected)}")
    return rows


def members(rows, field, keys):
    return {key: {s for s, row in rows.items() if key in row[field]} for key in keys}


class Survey:
    def __init__(self, path=DATA):
        """Read a single population. The study identifier joins all evidence."""
        path = Path(path)
        def read(name):
            return json.loads((path / (name + ".json")).read_text(encoding="utf-8-sig"))

        self.papers = indexed(read_csv(path / "survey_coding.csv"), "papers")
        self.ids = set(self.papers)
        indexed(self.papers.values(), "papers", "citation")
        if len(self.ids) != 265:
            raise ValueError("The included population must contain 265 unique papers")
        self.evidence = indexed(read("evidence"), "evidence", expected=self.ids)
        self.rules = read("purpose_rules")
        if set(self.rules) != set(PURPOSES):
            raise ValueError("Unexpected purpose definitions")
        self.conditions = read_csv(path / "survey_assessments.csv")
        self.work = {s: e["workflow"] for s, e in self.evidence.items() if "workflow" in e}
        self.appraisals = {s: e["appraisal"] for s, e in self.evidence.items() if "appraisal" in e}
        self.context, self.review, self.levels, self.purposes = {}, {}, {}, {}
        self.audit = self.papers
        for s, r in self.papers.items():
            if not all(r[k].strip() for k in ("title", "authors", "citation", "source_location")):
                raise ValueError(f"{s}: missing citation or locator")
            if not 2019 <= int(r["citation_year"]) <= 2026 or not r["source_url"].startswith(("https://", "http://")):
                raise ValueError(f"{s}: check year or URL")
            if r["source_sha256"] and not re.fullmatch("[0-9a-f]{64}", r["source_sha256"]):
                raise ValueError(f"{s}: invalid source checksum")
            fields = (*FEATURES, "learner_state_origin", "facing", "educational_level", "assessment_setting")
            self.context[s] = {k: {"value": r[k]} for k in fields}
            self.context[s]["implementation_status"] = r["implementation_status"]
            self.purposes[s] = {"purpose_groups": r["purpose_groups"].split("|")}
            self.review[s] = dict(outcome_type=r["outcomes"].split("|"), design=r["design"],
                                  assessment_findings=r["assessment_finding"],
                                  teacher_workflow_measured=self.work.get(s, {}).get("measured", "no"))
            self.levels[s] = {k: None if r["level_" + k] == "U" else int(r["level_" + k])
                              for k in MECHANISMS}
            outcomes = self.review[s]["outcome_type"]
            if set(outcomes) - set(OUTCOMES) - {"no_completed_evaluation", "unclear"} or len(outcomes) != len(set(outcomes)):
                raise ValueError(f"{s}: unexpected outcome")
            for key in ("technical", "learner", "delayed", "common", "focused_check", "separate_code_check", "omit_targeted", "omit_two_groups"):
                if r[key] not in ("yes", "no"):
                    raise ValueError(f"{s}: invalid flag {key}")
            if r["learner_comparison"] not in ("none", "narrow", "module", "policy"):
                raise ValueError(f"{s}: invalid comparison")
            if r["learner"] == "no" and (r["learner_comparison"] != "none" or r["delayed"] != "no"):
                raise ValueError(f"{s}: unexpected learner comparison or follow-up")
            masks = []
            for name in ("active", "tested", "action_tests", "action_comparisons"):
                mask = set(r[name].split("|")) - {"-"}
                if r[name] != ("|".join(k for k in "RGOLC" if k in mask) or "-"):
                    raise ValueError(f"{s}: invalid {name}")
                masks.append(mask)
            active, tested, action, changes = masks
            multi = r["technical"] == "yes" and len(active) >= 2
            decision = self.evidence[s].get("decision")
            if multi != bool(decision) or (r["common"] == "yes" and not multi):
                raise ValueError(f"{s}: inconsistent decision evidence")
            if not changes <= action <= tested <= active or (action and r["common"] != "yes"):
                raise ValueError(f"{s}: invalid test linkage")
            if r["common"] == "yes" and (not decision.get("action") or decision.get("inputs") != r["active"]):
                raise ValueError(f"{s}: check the common action and its inputs")
        for sid in self.ids:
            lev = self.levels[sid]
            if set(lev) != set(MECHANISMS) or any(
                n is not None and (type(n) is not int or n not in range(6))
                for n in lev.values()
            ):
                raise ValueError(f"{sid}: unexpected mechanism or level")
            criterion = self.audit[sid]["criterion_type"]
            n = lev["competency_outcome"]
            if (criterion not in CRITERIA or (n is None) != (criterion == "unclear")
                    or (n == 0) != (criterion == "undocumented")):
                raise ValueError(f"{sid}: {criterion} does not match level {n}")
            for feat in FEATURES:
                if self.context[sid][feat]["value"] not in CODES:
                    raise ValueError(f"{sid}: unexpected {feat} code")
            groups = self.purposes[sid]["purpose_groups"]
            if not isinstance(groups, list) or set(groups) - set(PURPOSES) or len(set(groups)) != len(groups):
                raise ValueError(f"{sid}: check purpose assignments")
            if not isinstance(self.review[sid]["outcome_type"], list):
                raise ValueError(f"{sid}: expected a list of outcomes")
        self.purpose = members(self.purposes, "purpose_groups", PURPOSES)
        self.outcome = members(self.review, "outcome_type", OUTCOMES)
        self.technical = self.outcome["technical_output"]
        self.operational = {
            k: {s for s, lev in self.levels.items() if lev[k] in (4, 5)} for k in MECHANISMS
        }
        self.direct = {
            k: {s for s in self.operational[k] if self.levels[s][k] == 5} for k in MECHANISMS
        }
        self.any_use = set.union(*self.operational.values())
        self.any_test = set.union(*self.direct.values())
        self.tests = self.read_tests(read_csv(path / "survey_tests.csv"))
        if set(self.work) != self.outcome["teacher_workflow"]:
            raise ValueError("Check workflow coverage against the outcome codes")
        indexed(self.conditions, "conditions", "outcome_id")
        self.reported = [r for r in self.conditions if r["result_reported"] == "yes"]
        learning = self.outcome["human_learning"]
        if {r["study_id"] for r in self.reported} != learning:
            raise ValueError("Reported assessment conditions and assessments cover different papers")
        if not learning <= self.appraisals.keys() <= self.ids:
            raise ValueError("Appraisal records missing or outside this sample")
        if not {r["study_id"] for r in self.conditions} <= self.ids:
            raise ValueError("An assessment condition is outside this sample")
        for sid, row in self.review.items():
            status = row["assessment_findings"]
            if status not in ("yes", "no", "unclear") or (status == "yes") != (sid in learning):
                raise ValueError(f"{sid}: check assessment status against outcome codes")
        domains = {"comparator_suitability", "baseline_differences", "outcome_validity",
                   "assessment_independence", "attrition", "reporting_completeness"}
        if any(not domains <= a.keys() for a in self.appraisals.values()):
            raise ValueError("Incomplete appraisal")
        for sid in learning:
            if not self.evidence[sid].get("learner_contrast", {}).get("conditions_or_analysis"):
                raise ValueError(f"{sid}: missing learner comparison evidence")
        for sid, item in self.appraisals.items():
            for field in domains:
                if re.search(r"\b(?:Verify|Check)\b", str(item[field])):
                    raise ValueError(f"{sid}: unresolved appraisal prompt in {field}")
        if len(self.appraisals) != 69 or len(self.conditions) != 107 or len(self.reported) != 104:
            raise ValueError("Check appraisal or outcome record coverage")

    def read_tests(self, rows):
        tests = {}
        for row in rows:
            s, m = key = row["study_id"], row["mechanism"]
            if key in tests or s not in self.ids or m not in MECHANISMS:
                raise ValueError(f"Unknown or duplicate mechanism audit pair {key}")
            level = self.levels[s][m]
            kind = row["test_type"]
            if str(level) != row["level"] or level not in (4, 5):
                raise ValueError(f"{key}: mechanism audit disagrees with level {level}")
            if kind not in TESTS or (kind == "none") != (level == 4):
                raise ValueError(f"{key}: check test type {kind} and level {level}")
            if not row["evidence"].strip() or not row["source_location"].strip():
                raise ValueError(f"{key}: missing audit evidence or pages")
            tests[key] = kind
        required = {(s, m) for m in MECHANISMS for s in self.operational[m] & self.technical}
        if required != tests.keys():
            raise ValueError(f"Invalid technical pairs {sorted(required ^ tests.keys())}")
        return tests

    def samples(self):
        return {
            "overall": self.ids,
            "excluding_separate_code_check": {s for s, r in self.papers.items() if r["separate_code_check"] == "no"},
            "excluding_focused_screen": {s for s, r in self.papers.items() if r["focused_check"] == "no"},
            "without_uncertain_mechanisms": {s for s in self.ids if None not in self.levels[s].values()},
            "without_stratified_inclusions": self.ids - {'R00241', 'R00702', 'R00532', 'R00550', 'R00497', 'R00161', 'R00472', 'R00954'},
            "without_reason_check": self.ids - {'R00427', 'R00754', 'R00366', 'R00995', 'R00846', 'R00484', 'R00747', 'R00594', 'R00344', 'R00862', 'R00853', 'R00237', 'R00465'},
            "without_hpo": self.ids - {"S080"},
            "without_title_cues": self.ids - {"R00556", "R00776", "R00863", "R00953", "R00980", "R01166", "R01206"},
            "without_adaptive_math": self.ids - {"R00566"},
            "without_service_and_simulation_cases": self.ids - {"R00053","R00175"},
            "excluding_targeted_routes": {s for s, r in self.papers.items() if r["omit_targeted"] == "no"},
            "excluding_two_screening_groups": {s for s, r in self.papers.items() if r["omit_two_groups"] == "no"},
        }
