"""Architectural features and coverage of direct tests in the KAIS survey."""
import csv
from collections import Counter

from reportlab.pdfbase import pdfmetrics

from dataset import FEATURES, Survey
from derive import summary


FEATURE_LABELS = {
    "dialogue": "Dialogue",
    "external_tool_use": "External tool use",
    "retrieval": "External resource\nretrieval",
    "multi_agent_coordination": "Multi-agent\ncoordination",
    "learner_state": "Learner or\ntask state",
    "planning": "Planning",
    "structured_domain_knowledge": "Structured domain\nknowledge",
}
STATUS = ("implemented_as_reported", "mixed_prototype_and_proposal", "proposed")
SAMPLES = (
    ("overall", "Detailed subset"),
    ("original_papers", "Initial selection"),
    ("excluding_explicit_preprints", "Excluding 33\npreprint citations"),
    ("excluding_flagged_source_copies", "Excluding 51\nflagged sources"),
    ("one_paper_per_family", "One paper per\nrelated group"),
    ("original_excluding_22_flagged_at_baseline", "Unflagged\ninitial papers"),
)
INK, MUTED = "#202326", "#43474B"
RULE, GRID, WHITE = "#777B7E", "#DADCDD", "#FFFFFF"
SYSTEM_STATUS = ("#3C5874", "#859BAD", "#D0DAE2")
TEST_COVERAGE = ("#D6DFDB", "#819E91", "#2F5146")
WIDTH = 370.6


def _feature_rows(d):
    if FEATURE_LABELS.keys() != set(FEATURES):
        raise ValueError("Check the list of architecture features.")
    rows = []
    for key, label in FEATURE_LABELS.items():
        counts = Counter(r[key]["value"] for r in d.context.values())
        statuses = Counter(r["implementation_status"] for r in d.context.values()
                           if r[key]["value"] == "yes")
        status = tuple(statuses[k] for k in STATUS)
        other = tuple(counts[k] for k in ("unclear", "not_documented", "no"))
        if sum(status) != counts["yes"] or sum(status + other) != len(d.ids):
            raise ValueError(f"Check system status and feature codes for {key}.")
        rows.append((label, counts["yes"], status, other))
    return sorted(rows, key=lambda row: -row[1])


def _coverage_rows(d, data):
    with (data / "expanded_papers.csv").open(encoding="utf-8-sig", newline="") as stream:
        survey = list(csv.DictReader(stream))
    full = [0, 0, 0]
    for r in survey:
        active = set(r["active"].split("|")) - {"-"}
        if r["technical"] != "yes" or len(active) < 2:
            continue
        tests = set(r["tested"].split("|")) - {"-"}
        if not tests <= active:
            raise ValueError(f"Check direct tests for {r['record']}.")
        full[0 if not tests else 2 if tests == active else 1] += 1
    rows = [("Full survey", len(survey), sum(full), tuple(full))]
    samples = d.samples()
    for key, label in SAMPLES:
        ids = samples[key]
        multiple = summary(d, ids & d.technical)["two_or_more_types_at_4_or_5"]
        counts = tuple(multiple["counts"][k] for k in ("none", "partial", "all"))
        if not 0 < sum(counts) == multiple["papers"] <= len(ids):
            raise ValueError(f"Check direct tests for {key}.")
        rows.append((label, len(ids), multiple["papers"], counts))
    return rows


def _text(chart, x, y, label, size=8.2, bold=False, color=INK, align="center"):
    chart.label(x, y, label, size, bold, color, align)


def _header(chart, start, end, title):
    _text(chart, (start + end) / 2, 6, title, 8.3, True)
    chart.line(start, 14, end, 14, RULE, .55)


def _key(chart, positions, labels, colors):
    for x, name, shade in zip(positions, labels, colors):
        _text(chart, x, 26, name, 8, False, MUTED)
        chart.box(x - 9, 40, 18, 4, shade)


def _stack(chart, left, y, counts, colors, unit, height):
    x = left
    for n, shade in zip(counts, colors):
        if n:
            w = unit * n
            chart.box(x, y, w, height, shade)
            x += w
    return x


def _feature_figure(d, chart):
    rows = _feature_rows(d)
    top, step = 47, 25
    end = top + len(rows) * step
    g = chart(end + 1, "Architectural features by system status")
    left, right = 82, 163
    statuses, other = (200, 228, 258), (292, 324, 356)
    shades = SYSTEM_STATUS
    _text(g, .2, 31, "Feature", 8.5, True, align="left")
    _header(g, left, 184, "Papers with feature")
    _header(g, 189, 274, "System status")
    _header(g, 279, WIDTH, "Other papers")
    _key(g, statuses, ("Built", "Mixed", "Design\nonly"), shades)
    for x, name in zip(other, ("Unclear", "Not\nstated", "Absent")):
        _text(g, x, 30, name, 8, False, MUTED)
    max_count = max(row[1] for row in rows)
    unit = (right - left) / max_count
    for n in range(0, max_count + 1, 50):
        x = left + unit * n
        _text(g, x, 34, n, 8, False, MUTED)
        g.line(x, 41, x, end, RULE if not n else GRID, .45)
    g.line(0, top, WIDTH, top, RULE, .55)
    for i, (name, n, status, others) in enumerate(rows):
        y = top + step * (i + .5)
        _text(g, .2, y, name, 8.1, align="left")
        x = _stack(g, left, y, status, shades, unit, 12.5)
        # A total can straddle a vertical grid line.
        extent = pdfmetrics.stringWidth(str(n), "VeraBold", 8.4)
        g.box(x + .3, y, extent + 4, 12.5, WHITE)
        _text(g, x + 3, y, n, 8.4, True, align="left")
        for px, count in zip(statuses + other, status + others):
            _text(g, px, y, count, 8.45)
        if i < len(rows) - 1:
            g.line(0, y + step / 2, WIDTH, y + step / 2, GRID, .45)
    for x in (186.5, 276.5):
        g.line(x, top, x, end, GRID, .6)
    g.line(0, end, WIDTH, end, RULE, .65)
    return g.finish()


def _coverage_figure(d, chart, data):
    rows = _coverage_rows(d, data)
    top, step = 47, 25
    end = top + len(rows) * step
    g = chart(end + 1, "Direct tests of grounding mechanisms by sample")
    left, right = 164, 265
    shades = TEST_COVERAGE
    counts_at = (286, 321, 356)
    _text(g, .2, 31, "Sample", 8.5, True, align="left")
    _header(g, 84, 155, "Papers")
    _text(g, 99, 30, "Total", 8, False, MUTED)
    _text(g, 136, 30, "Eligible", 8, False, MUTED)
    _header(g, left, WIDTH, "Mechanisms tested directly")
    _key(g, counts_at, ("None", "Some", "All"), shades)
    g.line(0, top, WIDTH, top, RULE, .55)
    for pct, align in ((0, "left"), (50, "center"), (100, "right")):
        x = left + (right - left) * pct / 100
        _text(g, x, 32, f"{pct}%", 8, False, MUTED, align)
        g.line(x, 40, x, end, GRID, .45)
    for i, (label, total, eligible, counts) in enumerate(rows):
        y = top + step * (i + .5)
        _text(g, .2, y, label, 8.1, i == 0, align="left")
        _text(g, 99, y, total, 8.45)
        _text(g, 136, y, eligible, 8.45, True)
        _stack(g, left, y, counts, shades, (right - left) / eligible, 14.5)
        for x, n in zip(counts_at, counts):
            _text(g, x, y, n, 8.45, x == counts_at[-1])
        if i < len(rows) - 1:
            g.line(0, y + step / 2, WIDTH, y + step / 2, GRID, .45)
    g.line(0, end, WIDTH, end, RULE, .65)
    return g.finish()


def comparison_figures(data, Chart):
    """Return vector PDFs at the same text width as the other survey figures."""
    d = Survey(data)
    return {
        "Figure_3_architectural_features.pdf": _feature_figure(d, Chart),
        "Figure_9_direct_test_coverage.pdf": _coverage_figure(d, Chart, data),
    }
