"""Read the public coding of 65 additional papers alongside the 168 earlier records.

Run python analysis/extend_coding.py to rebuild the complete in-memory survey
and verify all joins. No private inputs are required. The optional --import-form
is for the authors to refresh only the sanitized public export.
"""
import argparse
import json
import re
from pathlib import Path

if __package__:
    from .dataset import DATA, FEATURES, MECHANISMS, Survey, indexed, read_csv
else:
    from dataset import DATA, FEATURES, MECHANISMS, Survey, indexed, read_csv

DOMAINS = ("comparator_suitability", "baseline_differences", "outcome_validity",
           "assessment_independence", "attrition", "reporting_completeness")
DESCRIPTORS = ("facing", "educational_level", "assessment_setting", "learner_state_origin")
MEASURE = ("outcome_family", "ai_availability", "scoring_agent", "timing_category",
           "transfer_result_reported", "result_reported", "source_pdf_pages", "finding_paraphrase")
OPTIONAL = (*DOMAINS, "strands", "evidence_form", "workflow_note")
PUBLIC = ("implementation_status", *DESCRIPTORS, "purpose_groups", *FEATURES,
          "criterion_type", "design", "other_outcomes", "source_location")
FILENAME = "author_coding_65.json"


def clean_export(form, core):
    """Whitelist confirmed selections. Keep the notes independent of classification flags."""
    output = []
    answers = form["answers"]
    for row in sorted(form["records"], key=lambda r: r["id"]):
        sid = row["id"]
        answer = answers[sid]
        fields = row["selection"]
        if (row["status"] != "confirmed" or not row["source_checked"] or row["issues"]
                or answer["fields"] != fields or answer["status"] != row["status"]
                or answer["source_checked"] != row["source_checked"]
                or answer["notes"] != row["notes"] or answer["correction"] != row["correction"]
                or [item["fields"] for item in answer["measures"]] != row["outcome_rows"]):
            raise ValueError(f"{sid}: check source confirmation and agreement between export sections")
        if any(core[sid][key] != value for key, value in row["original_core"].items()):
            raise ValueError(f"{sid}: check earlier AGE coding")
        rec = dict(study_id=sid, source_url=row["url"], doi=row["doi"],
                   source_sha256=row["source_sha256"], source_checked=True,
                   correction_flag=row["correction"], author_note=row["notes"].strip(),
                   fields_changed=fields != row["suggested"],
                   measures_changed=row["outcome_rows"] != row["suggested_measures"])
        rec.update({k: fields[k] for k in PUBLIC})
        rec.update({k: fields[k] for k in OPTIONAL if k in fields})
        rec["grounding_levels"] = {m: None if fields[m] == "U" else int(fields[m]) for m in MECHANISMS}
        rec["test_types"] = {m: fields["test_" + m] for m in MECHANISMS if "test_" + m in fields}
        rec["measures"] = [{k: item[k] for k in MEASURE} for item in row["outcome_rows"]]
        output.append(rec)
    return dict(method="Source checking by one author with suggested classifications and notes.",
                scope="Additional coding of 65 included papers. Flags annotate the findings and do not change eligibility.",
                records=output)


def extend(d, path, public, audit):
    """Expand the existing dictionaries before Survey computes memberships."""
    core = indexed(read_csv(path / "expanded_papers.csv"), "AGE", "record")
    d.coding65 = indexed(public["records"], "author coding", expected=core.keys() - d.ids)
    if len(d.coding65) != 65 or len(core) != 233 or not d.ids <= core.keys():
        raise ValueError("Check the two disjoint paper sets")
    sources = (r for name in ("screening_reassessment", "metadata94", "priority24")
               for r in read_csv(path.parent / "methodology" / (name + ".csv"))
               if r["record"] in d.coding65)
    sources = indexed(sources, "additional source evidence", "record", d.coding65.keys())
    for sid, f in d.coding65.items():
        p, source = core[sid], sources[sid]
        pages, note = f["source_location"], f["author_note"]
        if (not f["source_checked"] or not pages.strip() or source["status"] != "include"
                or source["doi"] != f["doi"] or not re.match(r"^https?://", f["source_url"])
                or (f["correction_flag"] and not note)):
            raise ValueError(f"{sid}: incomplete source record")
        lev = f["grounding_levels"]
        if {m for m in MECHANISMS if lev[m] == 5} != f["test_types"].keys():
            raise ValueError(f"{sid}: missing or extra direct test classification")
        for label, valid in (("active", (4, 5)), ("tested", (5,))):
            mask = {c for c, m in zip("RGOLC", MECHANISMS) if lev[m] in valid}
            if mask != set(p[label].split("|")) - {"-"}:
                raise ValueError(f"{sid}: {label} levels disagree with AGE")
        outcomes = [k for k in f["other_outcomes"] if k != "none_additional"]
        if p["technical"] == "yes":
            outcomes.append("technical_output")
            for m in MECHANISMS:
                if lev[m] in (4, 5):
                    audit.append(dict(study_id=sid, mechanism=m, level=str(lev[m]), old_level="",
                                      test_type=f["test_types"].get(m, "none"),
                                      evidence=source["reason"], pdf_pages=pages))
        if p["learner"] == "yes":
            outcomes.append("human_learning")
        if not outcomes or len(set(outcomes)) != len(outcomes):
            raise ValueError(f"{sid}: incomplete or duplicate outcome coding")
        # Carry descriptive fields only where coded, leaving unsupported details blank.
        paper = dict.fromkeys(d.papers["S001"], "")
        paper.update(study_id=sid, bibkey=p["citation"], citation_year=p["citation_year"],
                     title=p["title"], doi=f["doi"], url=f["source_url"],
                     source_pdf_sha256=f["source_sha256"], publication_status_as_recorded="not_coded")
        d.papers[sid] = paper
        version = dict.fromkeys(d.versions["S001"], "")
        version.update(study_id=sid, bibkey=p["citation"], citation_year=p["citation_year"],
                       consulted_url=f["source_url"], source_pdf_sha256=f["source_sha256"],
                       publication_status_as_recorded="not_coded", exclude_repository_sensitivity="not_coded")
        d.versions[sid] = version
        d.context[sid] = dict(study_id=sid, source_pages_checked=pages,
                              coverage="author_checked_with_suggestions",
                              implementation_status=f["implementation_status"])
        for k in (*FEATURES, *DESCRIPTORS):
            d.context[sid][k] = dict(value=f[k], pages=pages, note="")
        d.purposes[sid] = dict(study_id=sid, purpose_groups=f["purpose_groups"],
                               uncertain_additional_groups_excluded={})
        d.audit[sid] = dict(study_id=sid, criterion_type=f["criterion_type"],
                            criterion_pages=pages, purpose_pages=pages,
                            audit_scope="author_checked_with_suggestions")
        findings = note or source["findings"]
        sample = ""
        if sid == "R00497":
            # Use the result denominator, not the historical enrollment description.
            if not note.startswith("13 patient participants") or not f["correction_flag"]:
                raise ValueError("Check the comprehension sample in Table 6")
            sample = "13 patient participants in Table 6 (5, 4 and 4)."
            findings = f["measures"][0]["finding_paraphrase"]
        d.status[sid] = "author_reviewed_extension"
        d.levels[sid] = lev
        review = dict.fromkeys(d.review["S001"], "")
        review.update(study_id=sid, design=f["design"], design_pages=pages,
                      outcome_type=outcomes, outcomes_and_findings=findings, outcome_pages=pages,
                      assessment_findings=p["learner"], human_sample=sample,
                      eligibility_reason=source["reason"], eligibility_pages=source["locator"],
                      grounding_levels=lev, grounding_pages=pages, evidence_observed=findings,
                      grounding_actually_used=source["reason"], delayed_retention=p["delayed"],
                      transfer_test="unclear", validity_limits=[],
                      teacher_workflow_measured="yes" if "teacher_workflow" in outcomes else "no",
                      human_verification_status="author_checked_with_suggestions",
                      baseline_extraction_status=d.status[sid])
        d.review[sid] = review
        if "teacher_workflow" in outcomes:
            d.work[sid] = dict(study_id=sid, strands=f["strands"], evidence_form=f["evidence_form"],
                               measure=f["workflow_note"], finding=f["workflow_note"], limitation="",
                               human_sample=sample, source_pdf_pages=pages, source_reference=f["source_url"],
                               related_workflow_reports=[])
        if bool(f["measures"]) != (p["learner"] == "yes"):
            raise ValueError(f"{sid}: check assessment coverage")
        if f["measures"]:
            appraisal = {k: dict(value=f[k], source_pdf_pages=pages) for k in DOMAINS}
            appraisal.update(study_id=sid, assessment_findings="yes",
                             appraisal_review_status="author_checked_with_suggestions",
                             human_sample=dict(value=sample, source_pdf_pages=pages),
                             principal_finding=dict(value=findings, source_pdf_pages=pages))
            d.appraisals[sid] = appraisal
        for n, item in enumerate(f["measures"], 1):
            d.conditions.append(dict(item, study_id=sid, outcome_id=f"{sid}-O{n:02}",
                                     condition=item["outcome_family"], transfer_administration="unclear",
                                     interpretation_note=""))
        if any(item["timing_category"] == "delayed" and item["result_reported"] == "yes"
               for item in f["measures"]) != (p["delayed"] == "yes"):
            raise ValueError(f"{sid}: delayed timing disagrees with AGE")
    d.ids = set(d.papers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--import-form", type=Path, help="Local author export, never redistributed")
    args = parser.parse_args()
    if args.import_form:
        core = indexed(read_csv(args.data / "expanded_papers.csv"), "AGE", "record")
        form = json.loads(args.import_form.read_text(encoding="utf-8-sig"))
        public = clean_export(form, core)
        text = json.dumps(public, ensure_ascii=False, indent=2) + "\n"
        if re.search(r"(?i)(?:\b[A-Z]:[\\/]|file://|/users/|@|confirmed_by|exported_at|reviewer_id)", text):
            raise ValueError("Check public fields for local paths or identity data")
        (args.data / FILENAME).write_text(text, encoding="utf-8")
    d = Survey(args.data, full=True)
    print(f"{len(d.ids)} papers, {len(d.reported)} reported measures, {len(d.work)} workflow papers.")


if __name__ == "__main__":
    main()
