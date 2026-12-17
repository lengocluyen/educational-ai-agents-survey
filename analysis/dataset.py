"""Read the public survey codes and check their consistency across files."""

import csv
import json
import re
from collections import defaultdict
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
PENDING = "prior_author_check_confirmed_grounding_update_pending"
NEW = "new_ai_extraction_pending_author_check"
CONFIRMED = "author_check_confirmed"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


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
    def __init__(self, path=DATA, full=False):
        """Read the historical coding, optionally adding the 65 author-reviewed papers."""
        path = Path(path)
        self.full = full
        def read(name):
            return json.loads((path / (name + ".json")).read_text(encoding="utf-8-sig"))

        self.papers = indexed(read_csv(path / "papers.csv"), "papers")
        self.ids = set(self.papers)
        if not self.ids or not all(re.fullmatch(r"S\d+", sid) for sid in self.ids):
            raise ValueError("Check paper identifiers in papers.csv")
        indexed(self.papers.values(), "papers", "bibkey")
        self.review = indexed(read("review_extraction"), "review", expected=self.ids)
        self.context = indexed(read("architecture_context"), "architecture", expected=self.ids)
        purposes = read("educational_purposes")
        self.rules = purposes["group_rules"]
        self.purposes = indexed(purposes["records"], "purposes", expected=self.ids)
        self.audit = indexed(read_csv(path / "secondary_audit.csv"), "secondary audit",
                             expected=self.ids)
        self.levels = {s: r["grounding_levels"] for s, r in self.review.items()}
        # Baseline provenance fixes the historical subsets independently of later checks.
        self.status = {s: r["baseline_extraction_status"] for s, r in self.review.items()}
        self.assisted = {s for s, r in self.review.items()
                         if r["human_verification_status"] == "assisted_source_check_six_fields"}
        self.versions = indexed(read_csv(path.parent / "methodology" / "source_versions.csv"),
                                "source versions", expected=self.ids)
        self.flagged_sources = {s for s, r in self.versions.items()
                                if r["exclude_repository_sensitivity"] == "yes"}
        if self.ids - self.assisted != {"S167", "S168", "S169"}:
            raise ValueError("Check coverage of the six assisted fields")
        self.historical_ids = self.ids.copy()
        self.coding65 = {}
        audit = read_csv(path / "mechanism_audit.csv")
        self.work = indexed(read("teacher_workflow")["records"], "workflow")
        self.appraisals = indexed(read("assessment_appraisals"), "appraisals")
        self.conditions = read("assessment_conditions")["records"]
        if full:
            if __package__:
                from .extend_coding import extend
            else:
                from extend_coding import extend
            extend(self, path, read("author_coding_65"), audit)
            indexed(self.papers.values(), "all papers", "bibkey")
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
            if self.status[sid] not in (PENDING, CONFIRMED, NEW, "author_reviewed_extension"):
                raise ValueError(f"{sid}: unexpected extraction status {self.status[sid]}")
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
        self.tests = self.read_tests(audit)
        self.changed_levels = {r["study_id"] for r in audit
                               if r["old_level"] and r["old_level"] != r["level"]}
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
            if sid in self.appraisals and self.appraisals[sid]["assessment_findings"] != status:
                raise ValueError(f"{sid}: inconsistent appraisal and assessment status")
        self.preprints = {s for s, r in self.papers.items()
                          if r["publication_status_as_recorded"] == "explicit_preprint"}
        self.families = defaultdict(set)
        for sid, paper in self.papers.items():
            if paper["related_paper_family"].strip():
                self.families[paper["related_paper_family"].strip()].add(sid)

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
            if not row["evidence"].strip() or not row["pdf_pages"].strip():
                raise ValueError(f"{key}: missing audit evidence or pages")
            tests[key] = kind
        required = {(s, m) for m in MECHANISMS for s in self.operational[m] & self.technical}
        if required - tests.keys():
            raise ValueError(f"Missing technical audit pairs {sorted(required - tests.keys())}")
        return tests

    def samples(self):
        # Source versions, preprint status and family links were coded for the
        # historical set only. Within a family, keep the lowest numerical ID.
        repeats = set()
        for ids in self.families.values():
            repeats |= ids - {min(ids, key=lambda s: int(s[1:]))}
        original = {s for s in self.historical_ids if self.status[s] != NEW}
        pending = {s for s in original if self.status[s] == PENDING}
        return {
            "overall": self.ids,
            "excluding_explicit_preprints": self.historical_ids - self.preprints,
            "excluding_flagged_source_copies": self.historical_ids - self.flagged_sources,
            "without_uncertain_mechanisms": {s for s in self.ids if None not in self.levels[s].values()},
            "one_paper_per_family": self.historical_ids - repeats,
            "original_papers": original,
            "original_excluding_four_initial_queries": original - (pending - self.changed_levels),
            "original_excluding_22_flagged_at_baseline": original - pending,
        }
