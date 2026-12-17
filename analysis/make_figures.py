"""Reproduce the selection flow and eight quantitative survey figures.

Run python analysis/make_figures.py from the repository root. Inputs default
to data/ beside analysis/. Outputs default to figures/ in the working directory.
Use --data and --output to override paths. Use --check to verify that existing
PDF files match a fresh in-memory rendering with the same ReportLab version.
"""
import argparse
import math
from collections import Counter
from io import BytesIO
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from dataset import Survey, read_csv, HERE
from selection_figure import paper_flow
from vos_build import map_records, THRESHOLD
from comparison_figures import comparison_figures

WIDTH = 370.6  # Final single-column width in PDF points.
INK, MUTED, GRID = "#202326", "#43474B", "#DADCDD"
BLUE, LIGHT_BLUE = "#3C5874", "#9DADBD"
EVALUATED, UNSPECIFIED = "#456658", "#BEC4C1"
REG, BOLD = "Vera", "VeraBold"
fonts = Path(reportlab.__file__).parent / "fonts"
for face, file in [(REG, "Vera.ttf"), (BOLD, "VeraBd.ttf")]:
    pdfmetrics.registerFont(TTFont(face, str(fonts / file)))

MECHANISMS = {
    "competency_outcome": "Objectives, assessment\ncriteria and competencies",
    "document_retrieval": "External resource retrieval",
    "learner_model": "Learner model",
    "knowledge_graph": "Knowledge graph",
    "ontology_semantic_web": "Ontology or Semantic Web",
}

# The categories below can overlap, including within a single group.
CONDITIONS = [
    ("AI access", "ai_availability", [
        ("assisted", "With AI assistance"),
        ("explicit_unaided", "Explicitly without AI assistance"),
        ("not_reported", "AI access not reported"),
        ("unclear", "AI access unclear"),
    ]),
    ("Scoring", "scoring_agent", [
        ("human", "Human scoring"),
        ("automated", "Automated scoring"),
        ("unspecified", "Scorer not specified"),
    ]),
    ("Timing", "timing_category", [
        ("during_intervention", "During the intervention"),
        ("immediate_or_end_course", "Immediate or end of course"),
        ("delayed", "Delayed assessment"),
        ("unclear", "Timing unclear"),
    ]),
    ("Transfer", "transfer_result_reported", [
        ("yes", "Separate result for a new task"),
        ("not_identified", "No separate result identified"),
        ("unclear", "Transfer reporting unclear"),
    ]),
]


PURPOSES = [
    ("instruction", "Tutoring, explanation\nand practice"),
    ("assessment", "Assessment, diagnosis\nand feedback"),
    ("sequencing", "Learning paths and\nrecommendations"),
    ("teaching", "Teaching and material\nsupport"),
    ("reflection", "Reflection, collaboration\nand teaching to learn"),
    ("simulation", "Simulation and role-play"),
    ("infrastructure", "Governance, access\nand infrastructure"),
]
COLS = [
    (None, "All\npapers", 47),
    ("technical_output", "Technical\noutputs", 45),
    ("assisted_task_performance", "AI-aided\nwork", 38),
    ("human_learning", "Knowledge\nor skills", 48),
    ("perceptions_usability", "Perceptions\nor usability", 51),
    ("teacher_workflow", "Teacher\nworkflow", 41),
]
KEYS = [
    ("Directly tested", "#573523"),
    ("Used without a direct test", "#8A5438"),
    ("Explicitly represented", "#C59978"),
    ("Mention or design guidance", "#E7CCB4"),
    ("Unclear", "#FFFFFF"),
    ("Undocumented", "#EDECE9"),
]


def read_data(folder):
    d = Survey(folder, full=True)
    full = read_csv(folder / "expanded_papers.csv")
    if len(full) != len(d.ids) or {r["record"] for r in full} != d.ids:
        raise ValueError("Check survey identifiers")
    reviews, purposes = d.review, d.purposes
    years = Counter(int(row["citation_year"]) for row in full)
    if not all(2019 <= year <= 2026 for year in years):
        raise ValueError("Publication year outside survey period")
    depth = {}
    for key in MECHANISMS:
        counts = Counter(v["grounding_levels"][key] for v in reviews.values())
        bar = (counts[5], counts[4], counts[3], counts[1] + counts[2], counts[None], counts[0])
        if sum(bar) != len(reviews):
            raise ValueError(f"Unknown grounding level for {key}")
        depth[key] = bar

    codes = {"competency_outcome": "C", "document_retrieval": "R", "learner_model": "L",
             "knowledge_graph": "G", "ontology_semantic_web": "O"}
    mechanisms = {}
    technical = [r for r in full if r["technical"] == "yes"]
    for key in MECHANISMS:
        active = {r["record"] for r in technical if codes[key] in r["active"].split("|")}
        direct = {r["record"] for r in technical if codes[key] in r["tested"].split("|")}
        if (active != d.technical & d.operational[key] or direct != d.technical & d.direct[key]):
            raise ValueError(f"Check survey grounding tests for {key}")
        mechanisms[key] = len(active), len(direct)

    findings = d.reported
    eligible = d.outcome["human_learning"]
    assessment = {}
    for _, field, categories in CONDITIONS:
        for code, _ in categories:
            ids = {r["study_id"] for r in findings if r[field] == code}
            assessment[field, code] = len(ids)

    matrix = {}
    for key, _ in PURPOSES:
        row = []
        for field, _, _ in COLS:
            ids = [sid for sid, p in purposes.items()
                   if key in p["purpose_groups"] and (not field or field in reviews[sid]["outcome_type"])]
            grounded = sum(any(c in (4, 5) for c in reviews[sid]["grounding_levels"].values())
                           for sid in ids)
            row.append((len(ids), grounded))
        matrix[key] = row
    return d, years, depth, mechanisms, assessment, len(eligible), matrix


class Chart:
    """All drawing coordinates use the printed size with y measured from the top."""
    def __init__(self, height, title):
        self.buffer = BytesIO()
        self.h = height
        self.c = Canvas(self.buffer, pagesize=(WIDTH, height), invariant=1, initialFontName=REG)
        self.c.setTitle(title)
        self.c.setAuthor("")
        self.c.setCreator("KAIS review")
        self.c.setPageCompression(1)

    def label(self, x, y, text, size=8.2, bold=False, color=INK, align="left"):
        face = BOLD if bold else REG
        self.c.setFont(face, size)
        self.c.setFillColor(HexColor(color))
        lines = str(text).split("\n")
        for i, line in enumerate(lines):
            w = pdfmetrics.stringWidth(line, face, size)
            start = x - w * {"left": 0, "center": 0.5, "right": 1}[align]
            if start < -0.01 or start + w > WIDTH + 0.01:
                raise ValueError(f"Label exceeds chart width: {line}")
            offset = (i - (len(lines) - 1) / 2) * size * 1.15
            self.c.drawString(start, self.h - y - offset - size * 0.34, line)

    def box(self, x, y, w, h, color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, self.h - y - h / 2, w, h, stroke=0, fill=1)

    def line(self, x1, y1, x2, y2, color=GRID, weight=0.48):
        self.c.setLineWidth(weight)
        self.c.setStrokeColor(HexColor(color))
        self.c.line(x1, self.h-y1, x2, self.h-y2)

    def axis(self, left, right, ticks, top, bottom):
        step = (right - left) / ticks[-1]
        for n in ticks:
            x = left + step * n
            self.line(x, top, x, bottom, "#797D80" if n == 0 else GRID)
            self.label(x, top - 7, n, 8, color=MUTED, align="center")
        return step

    def finish(self):
        self.c.showPage()
        self.c.save()
        return self.buffer.getvalue()


def publication_years(years):
    g = Chart(166, "Survey papers by year of the cited version")
    total = sum(years.values())
    left, right, base = 22, WIDTH - 2, 145
    columns = range(2019, 2027)
    width = (right - left) / len(columns)
    maximum = max(years.values())
    tick = 10 if maximum < 65 else 20
    step = 117 / maximum
    for n in range(0, maximum + 1, tick):
        y = base - n * step
        g.line(left, y, right, y, GRID if n else MUTED, 0.42 if n else 0.75)
        g.label(left - 5, y, n, 9.0, False, MUTED, "right")
    g.label(left, 8, "Number of papers", 9.2, True)
    for i, year in enumerate(columns):
        x = left + (i + 0.5) * width
        n = years[year]
        h = n * step
        if n:
            g.box(x - width * 0.32, base - h/2, width * 0.64, h, LIGHT_BLUE if year == 2026 else BLUE)
        g.box(x - width*0.47, base - h - 12, 0.94*width, 21, "#FFFFFF")
        g.label(x, base - h - 17.8, n, 9.3, True, INK, "center")
        g.label(x, base - h - 7, f"({100 * n / total:.1f}%)", 8.95, False, INK, "center")
        g.label(x, base + 11.6, year, 9.05, False, INK, "center")
    return g.finish()


def grounding(values):
    g = Chart(177, "Direct tests of mechanisms in papers reporting technical outcomes")
    dark, light = "#2F5146", "#D6DFDB"
    for x, color, label in [(1, dark, "Directly tested"),
                            (118, light, "Used without a direct test")]:
        g.box(x, 7, 9, 8, color)
        g.label(x+13, 7, label, 8.2)
    g.line(0, 18, WIDTH, 18, "#888B8B")
    x0, x1 = 118, 295
    g.label(1, 34, "Grounding mechanism", 8.2, True)
    g.label((x0+x1)/2, 27, "Number of papers", 8.1, True, align="center")
    g.label(339, 34, "Tested / used", 8.1, True, align="center")
    maximum = max(row[0] for row in values.values())
    tick = 10 if maximum <= 70 else 20
    ticks = list(range(0, tick * max(1, math.ceil(maximum/tick)) + 1, tick))
    step = g.axis(x0, x1, ticks, 44, 174)
    for i, (key, name) in enumerate(MECHANISMS.items()):
        y = 57 + 26*i
        total, direct = values[key]
        g.label(1, y, name, 8.1)
        x = x0
        for n, color in [(direct, dark), (total - direct, light)]:
            if n:
                w = n * step
                g.box(x, y, w, 14.5, color)
                if x > x0:
                    g.line(x, y-7.25, x, y+7.25, "#FFFFFF", 0.6)
                x += w
        g.label(339, y, f"{direct} / {total}", 8.4, True, INK, "center")
    return g.finish()


def assessments(values, n_papers):
    g = Chart(306, f"Assessment conditions in {n_papers} papers reporting knowledge or skill results")
    x0, x1 = 153, 351
    g.label(1, 7, "Assessment condition", 8.5, True)
    g.label((x0+x1)/2, 7, "Number of papers", 8.5, True, align="center")
    g.line(0, 17, WIDTH, 17, "#888B8B")
    ticks = list(range(0, 5 * max(1, math.ceil(max(values.values())/5)) + 1, 5))
    step = g.axis(x0, x1, ticks, 34, 304)
    y = 28
    for j, (group, field, rows) in enumerate(CONDITIONS):
        if j:
            g.line(0, y-9, WIDTH, y-9)
        g.label(1, y, group, 8.3, True, "#324F44")
        for code, label in rows:
            y += 14.5
            n = values[field, code]
            g.label(9, y, label, 8.1)
            w = n*step
            if n:
                g.box(x0, y, w, 9, UNSPECIFIED if code in {"not_reported","unclear","unspecified","not_identified"} else EVALUATED)
            label_width = pdfmetrics.stringWidth(str(n), BOLD, 8.25)
            g.box(x0+w+2, y, label_width + 4, 9.5, "#FFFFFF")
            g.label(x0+w+4, y, n, 8.25, True)
        y += 22
    return g.finish()


def hatch(g, x, y, width, height):
    """Mark uncertain cases independently of the ordered shades used for levels."""
    for offset in range(2, math.ceil(width + height), 3):
        x0, x1 = max(0, offset - height), min(width, offset)
        if x1 > x0:
            g.line(x + x0, y + height / 2 - offset + x0,
                   x + x1, y + height / 2 - offset + x1, "#545657", .6)
    for edge in (y - height / 2, y + height / 2):
        g.line(x, edge, x + width, edge, "#727577", .42)


def draw_depth(g, depth, top, total):
    """Draw the highest documented level for each paper."""
    positions = [(0, 0), (135, 0), (260, 0), (0, 14), (135, 14), (260, 14)]
    for (text, color), (x, offset) in zip(KEYS, positions):
        g.box(x, top + offset, 9, 8.5, color)
        if text == "Unclear":
            hatch(g, x, top + offset, 9, 8.5)
        g.label(x + 13, top + offset, text, 8.05)
    g.line(0, top + 25, WIDTH, top + 25)
    g.label(0, top + 36, "Mechanism", 8.2, True, MUTED)
    g.label(WIDTH, top + 36, "Documentation range", 8.2, True, MUTED, "right")
    for j, (key, name) in enumerate(MECHANISMS.items()):
        row = depth[key]
        y = top + 63 + 40*j
        g.label(0, y - 14, name.replace("\n", " "), 8.6, True)
        documented = sum(row[:4])
        pct = f"{100 * documented / total:.1f}\u2013{100 * (documented + row[4]) / total:.1f}%"
        g.label(WIDTH, y - 14, pct, 8.55, True, "#65412F", "right")
        x = 0
        tiny = []
        for k, ((_, color), n) in enumerate(zip(KEYS, row)):
            if not n:
                continue
            w = WIDTH * n / total
            g.box(x, y, w, 13.3, color)
            if k == 4:
                hatch(g, x, y, w, 13.3)
            if x:
                g.line(x, y - 6.65, x, y + 6.65, "#FFFFFF", 0.55)
            label_width = pdfmetrics.stringWidth(str(n), BOLD, 8)
            if w >= label_width + (7 if k == 4 else 2.2):
                if k == 4:
                    g.box(x + (w - label_width)/2 - 1.5, y, label_width + 3, 10, "#FFFFFF")
                g.label(x + w/2, y, n, 8, True, "#FFFFFF" if k < 2 else "#000000", "center")
            else:
                tiny.append((x + w/2, n))
            x += w
        # Place counts for narrow segments underneath, keeping labels apart.
        if tiny:
            centers = [max(3.1, tiny[0][0])]
            for cx, _ in tiny[1:]:
                centers.append(max(centers[-1] + 8.1, cx))
            centers[-1] = min(centers[-1], WIDTH-3.1)
            for i in range(len(centers)-2, -1, -1):
                centers[i] = min(centers[i], centers[i+1]-8.1)
            for (cx, n), target in zip(tiny, centers):
                g.line(cx, y + 5.2, target, y + 9.3, MUTED, 0.6)
                g.label(target, y + 14, n, 8.0, True, INK, "center")


def shade(v):
    """Use one sequential scale for the legend and the within-purpose percentages."""
    stops = ("#F8FAF8", "#CBDAD2", "#93AEA0", "#58796C", "#203F35")
    i = min(int(v * 4), 3)
    left, right = (bytes.fromhex(c[1:]) for c in stops[i:i+2])
    return "#" + "".join(f"{round(a + (b-a) * (4*v-i)):02x}" for a, b in zip(left, right))


def fg(v):
    """Select the more legible text colour using relative luminance."""
    rgb = [n / 255 for n in bytes.fromhex(shade(v)[1:])]
    linear = [n / 12.92 if n <= .04045 else ((n + .055) / 1.055)**2.4 for n in rgb]
    lum = sum(k * n for k, n in zip((.2126, .7152, .0722), linear))
    return "#FFFFFF" if lum < .179 else "#000000"


def draw_outcomes(g, matrix, top):
    """Shade by outcome frequency within a purpose, never by the grounding subset."""
    g.label(0, top, "Share of papers in each group", 8, True, MUTED)
    for i, k in enumerate([0, 25, 50, 75, 100]):
        x = 162 + 41.7*i
        g.box(x, top, 40.8, 14.4, shade(k / 100))
        g.label(x + 20.4, top, f"{k}%", 8.0, True, fg(k / 100), "center")
    left = WIDTH - sum(c[2] for c in COLS)
    g.label(0.1, top + 27, "Educational purpose", 8.3, True)
    x = left
    for _, head, w in COLS:
        g.label(x + w/2, top + 27, head, 8.0, False, INK, "center")
        x += w
    g.line(0, top + 40, WIDTH, top + 40, "#797D80", 0.55)
    for i, (key, name) in enumerate(PURPOSES):
        y = top + 53.5 + i*25.8
        g.label(0.1, y, name, 8.05)
        x = left
        total = matrix[key][0][0]
        for (field, _, w), (n, grounded) in zip(COLS, matrix[key]):
            if total == 0 or not 0 <= grounded <= n <= total:
                raise ValueError(f"Inconsistent cell counts for {key} and {field}")
            rate = n / total
            if field:
                g.box(x + 0.8, y, w - 1.6, 24.3, shade(rate))
            g.label(x + w/2, y, f"{n} ({grounded})", 8.1, not field,
                    fg(rate) if field else INK, "center")
            x += w
        if i < len(PURPOSES) - 1:
            g.line(0, y + 12.9, left + COLS[0][2], y + 12.9, GRID, 0.4)
    g.line(0, top + 222, WIDTH, top + 222, "#797D80", 0.55)


def map_figure(d, kind):
    """Draw the saved VOSviewer coordinates at print size with paper-count weights."""
    architecture = kind == "age"
    _, _, document = map_records(d, kind)
    items = document["network"]["items"]
    edges = document["network"]["links"]
    title = "Architecture" if architecture else "Educational purpose"
    g = Chart(276, f"{title}, grounding and evaluation in {len(d.ids)} papers")
    c = g.c
    # Uniform transform of the two stored layouts. Label directions avoid nearby nodes.
    ox, oy, scale = (477, 317, 359) if architecture else (458, 361, 323)
    if architecture:
        sides = "T B T B L B T B B R T L T B L L T".split()
    else:
        sides = "R B T B B T T T R R L B R L B T B".split()
    a = WIDTH / 900.
    loc = {n["id"]: ((ox + n["x"] * scale) * a, (oy - n["y"] * scale) * a,
                      math.sqrt(n["weights"]["Papers"]) * 3.05 * a) for n in items}
    biggest = max(e["strength"] for e in edges)
    for edge in sorted(edges, key=lambda e: e["strength"]):
        if edge["strength"] < THRESHOLD:
            continue
        x1, y1, _ = loc[edge["source_id"]]
        x2, y2, _ = loc[edge["target_id"]]
        w = edge["strength"] / biggest
        # A shallow quadratic curve keeps intersecting paper links distinct.
        bend = .11
        dx, dy = (y1 - y2) * bend, (x2 - x1) * bend
        c.setStrokeColor(HexColor("#D1D4D5" if w > .4 else "#DFE1E2"))
        c.setLineWidth(.31 + 1.37 * w)
        c.bezier(x1, g.h-y1, (2*x1+x2)/3+dx, g.h-((2*y1+y2)/3+dy),
                 (x1+2*x2)/3+dx, g.h-((y1+2*y2)/3+dy), x2, g.h-y2)
    for item in items:
        x, y, radius = loc[item["id"]]
        color = ("#446484", "#975D3D", "#457660")[item["cluster"]-1]
        c.setFillColor(HexColor("#FFFFFF"))
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(1.25)
        c.circle(x, g.h-y, radius, stroke=1, fill=1)
        num = str(item["weights"]["Papers"])
        size = min(7.85, 1.58 * radius / pdfmetrics.stringWidth(num, BOLD, 1))
        g.label(x, y, num, size, True, color, "center")
    for item, side in zip(items, sides):
        x, y, radius = loc[item["id"]]
        label = item["label"]
        size = 8.05
        if not architecture and item["id"] == 13:
            label = "E: Technical\noutput"
        w = max(pdfmetrics.stringWidth(s, REG, size) for s in label.split("\n"))
        h = size * (1.12 + 1.15 * label.count("\n"))
        if side in ("L", "R"):
            x += (radius + 2.8 + w/2) * (1 if side == "R" else -1)
        else:
            y += (radius + 6.9) * (1 if side == "B" else -1)
        if architecture and item['id'] == 8:
            x += 18 * a
        x = max(w/2 + 1.7, min(x, WIDTH - w/2 - 1.7))
        if not size/2 <= y <= g.h - size/2:
            raise ValueError(f"Label exceeds chart height: {label}")
        g.box(x-w/2-.2, y, w+.4, h, "#FFFFFF")
        g.label(x, y, label, size, False, INK, "center")
    return g.finish()


def evidence_figures(data):
    d, years, levels, mech, assess, n_assessed, matrix = read_data(data)
    total = sum(next(iter(levels.values())))
    depth = Chart(253, f"Documentation of grounding mechanisms in {total} papers")
    draw_depth(depth, levels, 7, total)
    heatmap = Chart(234, f"Reported outcomes by educational purpose in {total} papers")
    draw_outcomes(heatmap, matrix, 9)
    return {
        **comparison_figures(data, Chart),
        "Figure_1_selection.pdf": paper_flow(data, Chart),
        "Figure_2_publication_years.pdf": publication_years(years),
        "Figure_7_grounding_depth.pdf": depth.finish(),
        "Figure_8_grounding_tests.pdf": grounding(mech),
        "Figure_10_assessment_conditions.pdf": assessments(assess, n_assessed),
        "Figure_12_purpose_outcomes.pdf": heatmap.finish(),
        "Figure_13_AGE_network.pdf": map_figure(d, "age"),
    }


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--data", type=Path, default=HERE.parent / "data")
    arg.add_argument("--output", type=Path, default=Path("figures"))
    arg.add_argument("--check", action="store_true")
    args = arg.parse_args()
    for name, figure in evidence_figures(args.data).items():
        target = args.output / name
        if args.check:
            if not target.is_file() or target.read_bytes() != figure:
                raise ValueError(f"{name} differs from a fresh chart. Verify data and ReportLab version.")
            print("Verified", name)
        else:
            args.output.mkdir(parents=True, exist_ok=True)
            target.write_bytes(figure)
            print("Wrote", name)


if __name__ == "__main__":
    main()
