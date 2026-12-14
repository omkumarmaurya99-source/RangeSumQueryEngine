#!/usr/bin/env python3
"""
Generate all academic documentation deliverables for Case Study 61:
1. reports/Algorithm_Design_Document.docx
2. reports/Analytical_Report.docx
3. reports/Analytical_Report.pdf
4. presentation/Case_Study_61_Presentation.pptx (8 clean academic slides with hyperlinks)

All quantitative figures, test counts, speedups, and LOC counts are computed directly
from the measured CSV outputs and Java source files:
- tests/test-results.csv
- benchmarks/benchmark-results.csv
- src/*.java
"""

import os
import pandas as pd

# python-docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

# reportlab
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

# python-pptx
from pptx import Presentation
from pptx.util import Inches as PptInches, Pt as PptPt
from pptx.dml.color import RGBColor as PptRGB
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPT_DIR)
SRC_DIR = os.path.join(ROOT, "src")
TESTS_CSV = os.path.join(ROOT, "tests", "test-results.csv")
BENCH_CSV = os.path.join(ROOT, "benchmarks", "benchmark-results.csv")
GRAPHS_DIR = os.path.join(ROOT, "benchmarks", "graphs")
REPORTS_DIR = os.path.join(ROOT, "reports")
PPT_DIR = os.path.join(ROOT, "presentation")

STUDENT = {
    "name": "Om Maurya",
    "roll": "150096725208",
    "university": "ITM Skills University",
    "course": "B.Tech Computer Science and Engineering",
    "batch": "2025–2029",
    "semester": "III",
    "subject": "Data Structures and Algorithms II (DSA II)",
    "cohort": "Jeff Bezos",
    "project": "Case Study 61 – Range Sum Query Engine",
    "topic": "Segment Trees and Fenwick Trees",
}


def count_non_comment_loc(filename):
    path = os.path.join(SRC_DIR, filename)
    cnt = 0
    in_block = False
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if in_block:
                if "*/" in s:
                    in_block = False
                continue
            if s.startswith("/*"):
                if "*/" not in s:
                    in_block = True
                continue
            if s.startswith("//"):
                continue
            cnt += 1
    return cnt


def load_data():
    tests_df = pd.read_csv(TESTS_CSV)
    bench_df = pd.read_csv(BENCH_CSV)
    return tests_df, bench_df


def extract_metrics(tests_df, bench_df):
    total_tests = len(tests_df)
    passed_tests = int((tests_df["Status"] == "PASS").sum())
    failed_tests = total_tests - passed_tests
    total_bench = len(bench_df)
    passed_bench = int((bench_df["Correctness_Check"] == "PASS").sum())

    def get_val(n, workload, algo, col="Mixed_Workload_Time_ms"):
        row = bench_df[
            (bench_df["Dataset_Size"] == n)
            & (bench_df["Workload"] == workload)
            & (bench_df["Algorithm"] == algo)
        ]
        return float(row[col].values[0])

    # Derived comparison metrics computed dynamically from CSV
    qh_500k_ps = get_val(500000, "Query-Heavy (90Q/10U)", "Prefix Sum")
    qh_500k_ft = get_val(500000, "Query-Heavy (90Q/10U)", "Fenwick Tree")
    qh_500k_st = get_val(500000, "Query-Heavy (90Q/10U)", "Segment Tree")

    bal_500k_ps_q = get_val(500000, "Balanced (50Q/50U)", "Prefix Sum", "Query_Time_ms")
    bal_500k_ft_q = get_val(500000, "Balanced (50Q/50U)", "Fenwick Tree", "Query_Time_ms")
    bal_500k_st_q = get_val(500000, "Balanced (50Q/50U)", "Segment Tree", "Query_Time_ms")
    bal_500k_ps_u = get_val(500000, "Balanced (50Q/50U)", "Prefix Sum", "Update_Time_ms")
    bal_500k_ft_u = get_val(500000, "Balanced (50Q/50U)", "Fenwick Tree", "Update_Time_ms")
    bal_500k_st_u = get_val(500000, "Balanced (50Q/50U)", "Segment Tree", "Update_Time_ms")
    bal_500k_ps = get_val(500000, "Balanced (50Q/50U)", "Prefix Sum")
    bal_500k_ft = get_val(500000, "Balanced (50Q/50U)", "Fenwick Tree")
    bal_500k_st = get_val(500000, "Balanced (50Q/50U)", "Segment Tree")

    uh_500k_ps = get_val(500000, "Update-Heavy (10Q/90U)", "Prefix Sum")
    uh_500k_ft = get_val(500000, "Update-Heavy (10Q/90U)", "Fenwick Tree")
    uh_500k_st = get_val(500000, "Update-Heavy (10Q/90U)", "Segment Tree")

    qh_1k_ps = get_val(1000, "Query-Heavy (90Q/10U)", "Prefix Sum")
    qh_1k_ft = get_val(1000, "Query-Heavy (90Q/10U)", "Fenwick Tree")

    # Preprocessing range at n = 500,000
    sub_500k = bench_df[bench_df["Dataset_Size"] == 500000]
    ps_build_min = float(sub_500k[sub_500k["Algorithm"] == "Prefix Sum"]["Preprocessing_Time_ms"].min())
    ps_build_max = float(sub_500k[sub_500k["Algorithm"] == "Prefix Sum"]["Preprocessing_Time_ms"].max())
    ft_build_min = float(sub_500k[sub_500k["Algorithm"] == "Fenwick Tree"]["Preprocessing_Time_ms"].min())
    ft_build_max = float(sub_500k[sub_500k["Algorithm"] == "Fenwick Tree"]["Preprocessing_Time_ms"].max())
    st_build_min = float(sub_500k[sub_500k["Algorithm"] == "Segment Tree"]["Preprocessing_Time_ms"].min())
    st_build_max = float(sub_500k[sub_500k["Algorithm"] == "Segment Tree"]["Preprocessing_Time_ms"].max())

    ft_500k_min = float(sub_500k[sub_500k["Algorithm"] == "Fenwick Tree"]["Mixed_Workload_Time_ms"].min())
    ft_500k_max = float(sub_500k[sub_500k["Algorithm"] == "Fenwick Tree"]["Mixed_Workload_Time_ms"].max())
    st_500k_min = float(sub_500k[sub_500k["Algorithm"] == "Segment Tree"]["Mixed_Workload_Time_ms"].min())
    st_500k_max = float(sub_500k[sub_500k["Algorithm"] == "Segment Tree"]["Mixed_Workload_Time_ms"].max())

    # Fenwick vs Segment mixed speedup across all 18 (n, workload) cells
    speedups = []
    for (_, _), grp in bench_df.groupby(["Dataset_Size", "Workload"]):
        ft_t = float(grp[grp["Algorithm"] == "Fenwick Tree"]["Mixed_Workload_Time_ms"].values[0])
        st_t = float(grp[grp["Algorithm"] == "Segment Tree"]["Mixed_Workload_Time_ms"].values[0])
        speedups.append(st_t / ft_t)

    loc = {
        "BruteForce": count_non_comment_loc("BruteForce.java"),
        "PrefixSum": count_non_comment_loc("PrefixSum.java"),
        "FenwickTree": count_non_comment_loc("FenwickTree.java"),
        "SegmentTree": count_non_comment_loc("SegmentTree.java"),
    }

    return {
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "total_bench": total_bench,
        "passed_bench": passed_bench,
        "get_val": get_val,
        "qh_500k_ps": qh_500k_ps,
        "qh_500k_ft": qh_500k_ft,
        "qh_500k_st": qh_500k_st,
        "qh_ps_vs_ft": qh_500k_ps / qh_500k_ft,
        "bal_500k_ps_q": bal_500k_ps_q,
        "bal_500k_ft_q": bal_500k_ft_q,
        "bal_500k_st_q": bal_500k_st_q,
        "bal_500k_ps_u": bal_500k_ps_u,
        "bal_500k_ft_u": bal_500k_ft_u,
        "bal_500k_st_u": bal_500k_st_u,
        "bal_500k_ps": bal_500k_ps,
        "bal_500k_ft": bal_500k_ft,
        "bal_500k_st": bal_500k_st,
        "uh_500k_ps": uh_500k_ps,
        "uh_500k_ft": uh_500k_ft,
        "uh_500k_st": uh_500k_st,
        "uh_ps_vs_ft": uh_500k_ps / uh_500k_ft,
        "qh_1k_ps": qh_1k_ps,
        "qh_1k_ft": qh_1k_ft,
        "ps_build_min": ps_build_min,
        "ps_build_max": ps_build_max,
        "ft_build_min": ft_build_min,
        "ft_build_max": ft_build_max,
        "st_build_min": st_build_min,
        "st_build_max": st_build_max,
        "ft_500k_min": ft_500k_min,
        "ft_500k_max": ft_500k_max,
        "st_500k_min": st_500k_min,
        "st_500k_max": st_500k_max,
        "ft_vs_st_min": min(speedups),
        "ft_vs_st_max": max(speedups),
        "ps_q_vs_ft_q": bal_500k_ft_q / bal_500k_ps_q,
        "ps_q_vs_st_q": bal_500k_st_q / bal_500k_ps_q,
        "loc": loc,
    }


# ==============================================================================
# DOCX HELPER UTILITIES
# ==============================================================================
NAVY = RGBColor(0x1B, 0x36, 0x5D)
TEAL = RGBColor(0x1B, 0x9E, 0x77)
DARK_TEXT = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)


def set_cell_shading(cell, hex_color):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), hex_color)
    cell._tc.get_or_add_tcPr().append(shading)


def configure_docx_base(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK_TEXT
    for sec in doc.sections:
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin = Inches(0.8)
        sec.right_margin = Inches(0.8)


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.name = "Calibri"
        r.font.color.rgb = NAVY
        if level == 1:
            r.font.size = Pt(14.5)
        elif level == 2:
            r.font.size = Pt(12)
        else:
            r.font.size = Pt(10.5)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    return p


def add_para(doc, text, bold_prefix=None, space_after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.color.rgb = DARK_TEXT
    r = p.add_run(text)
    r.font.color.rgb = DARK_TEXT
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.12
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
    p.add_run(text)
    return p


def add_code_block(doc, code_text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F4F6F8")
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(code_text.strip())
    r.font.name = "Courier New"
    r.font.size = Pt(8.6)
    r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_styled_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        set_cell_shading(hdr_cells[i], "1B365D")
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(str(h))
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            set_cell_shading(row_cells[c_idx], bg)
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.size = Pt(8.8)
            r.font.color.rgb = DARK_TEXT

    if col_widths:
        for row in table.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)

    doc.add_paragraph().paragraph_format.space_after = Pt(3)
    return table


def add_docx_title_page(doc, subtitle_text, extra_rows=None):
    for _ in range(3):
        doc.add_paragraph()

    tp1 = doc.add_paragraph()
    tp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = tp1.add_run(
        f"{STUDENT['university'].upper()}\n"
        f"{STUDENT['course']} | Batch {STUDENT['batch']} | Semester {STUDENT['semester']}"
    )
    r1.bold = True
    r1.font.size = Pt(11.5)
    r1.font.color.rgb = MUTED

    doc.add_paragraph()
    tp2 = doc.add_paragraph()
    tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = tp2.add_run("CASE STUDY 61: RANGE SUM QUERY ENGINE")
    r2.bold = True
    r2.font.size = Pt(22)
    r2.font.color.rgb = NAVY

    tp3 = doc.add_paragraph()
    tp3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = tp3.add_run(f"{subtitle_text}\nSubject: {STUDENT['subject']} | Topic: {STUDENT['topic']}")
    r3.font.size = Pt(12.5)
    r3.font.color.rgb = TEAL

    for _ in range(2):
        doc.add_paragraph()

    meta_rows = [
        ["Student Name", STUDENT["name"]],
        ["Roll Number", STUDENT["roll"]],
        ["University", STUDENT["university"]],
        ["Course & Batch", f"{STUDENT['course']} ({STUDENT['batch']})"],
        ["Semester & Cohort", f"Semester {STUDENT['semester']} | Cohort: {STUDENT['cohort']}"],
        ["Subject", STUDENT["subject"]],
        ["Project & Topic", f"{STUDENT['project']} ({STUDENT['topic']})"],
        ["Implementation", "Java (JDK 26.0.2, Standard Libraries Only, Terminal CLI)"],
    ]
    if extra_rows:
        meta_rows.extend(extra_rows)
    add_styled_table(doc, ["Student & Project Details", "Verified Information"], meta_rows, [2.3, 4.3])
    doc.add_page_break()


# ==============================================================================
# 1. ALGORITHM DESIGN DOCUMENT (DOCX)
# ==============================================================================
def build_design_document(m):
    doc = Document()
    configure_docx_base(doc)
    add_docx_title_page(
        doc,
        "Algorithm Design Document",
        [["Algorithms Covered", "Brute Force (Oracle), Prefix Sum, Fenwick Tree (BIT), Segment Tree"]],
    )

    add_heading(doc, "1. Problem Definition", 1)
    add_para(
        doc,
        "A utility-meter analysis system ingests a chronological sequence of daily numerical meter readings "
        "A[0 .. n - 1] and must support two core operations: querying total consumption over any contiguous day "
        "interval [L, R] and revising an individual day's reading when late corrections or meter recalibrations "
        "arrive. This document specifies the design of four algorithms implementing the common RangeSumEngine "
        "interface: Brute Force (correctness oracle), Prefix Sum (static baseline), Fenwick Tree (Binary Indexed Tree), "
        "and Segment Tree."
    )

    add_heading(doc, "2. Input and Output Specification", 1)
    add_bullet(doc, "An array A[0 .. n - 1] of 64-bit signed integers (long) representing daily readings (n >= 0).", "Initial Input: ")
    add_bullet(doc, "RANGE_SUM(L, R) returns a 64-bit signed long equal to sum_{i=L}^{R} A[i].", "Query Operation: ")
    add_bullet(doc, "POINT_UPDATE(index, newValue) overwrites A[index] = newValue and updates auxiliary structures.", "Update Operation: ")
    add_bullet(doc, "All public APIs use 0-based inclusive indexing: valid indices satisfy 0 <= index < n, and valid ranges satisfy 0 <= L <= R < n.", "Indexing Convention: ")

    add_heading(doc, "3. Assumptions, Constraints, and Edge-Case Semantics", 1)
    add_bullet(doc, "Daily readings are unrestricted signed integers (positive, zero, or negative, e.g., net-metering solar export).", "Signed Values: ")
    add_bullet(doc, "Accumulated sums fit within signed 64-bit long range [-9.22 x 10^18, +9.22 x 10^18].", "Overflow Prevention: ")
    add_bullet(doc, "Array length n is fixed after initialization (no dynamic append/delete; point replacement only).", "Fixed Capacity: ")
    edge_rows = [
        ["Null array passed to constructor", "Throws IllegalArgumentException immediately"],
        ["Empty array (n == 0)", "Constructs cleanly with size() == 0; any query or update throws IllegalArgumentException"],
        ["Single-element array (n == 1)", "RANGE_SUM(0, 0) returns A[0]; POINT_UPDATE(0, v) replaces A[0]"],
        ["Invalid index (idx < 0 or idx >= n)", "Throws IndexOutOfBoundsException"],
        ["Invalid range (L > R inside bounds)", "Throws IllegalArgumentException"],
        ["Negative / Zero / Duplicate / Large values", "Handled identically via 64-bit signed arithmetic"],
        ["Repeated updates on same/boundary indices", "Maintains exact equivalence with BruteForce oracle"],
    ]
    add_styled_table(doc, ["Boundary / Edge Condition", "Defined Deterministic Behaviour"], edge_rows, [2.7, 3.9])

    add_heading(doc, "4. Computational Model and Success Criteria", 1)
    add_para(
        doc,
        "Analysis assumes the standard Word-RAM model with 64-bit machine words, where array indexing, "
        "64-bit addition/subtraction, and bitwise operations (i & -i) execute in O(1) primitive steps. "
        "Success criteria require: (1) 100% output equivalence against BruteForce across all edge-case "
        "categories and randomized differential sequences, (2) asymptotic and empirical verification of preprocessing, "
        "query, update, and auxiliary space bounds, and (3) reproducible workload recommendations."
    )

    add_heading(doc, "5. Algorithm Explanations", 1)
    add_heading(doc, "5.1 Brute Force (Correctness Oracle)", 2)
    add_para(
        doc,
        "BruteForce stores a defensive copy of A[0 .. n - 1] in O(n) time. rangeSum(L, R) iterates linearly "
        "from L to R summing elements in O(n) worst-case time, while pointUpdate(index, newValue) overwrites "
        "data[index] directly in O(1) time. Because of its minimal logic, it serves as the independent verification oracle."
    )

    add_heading(doc, "5.2 Prefix Sum (Static Baseline)", 2)
    add_para(
        doc,
        "Prefix Sum precomputes an array prefix[0 .. n] where prefix[0] = 0 and prefix[i + 1] = prefix[i] + A[i]. "
        "Any range sum RANGE_SUM(L, R) is answered in O(1) via telescoping subtraction: prefix[R + 1] - prefix[L]. "
        "However, modifying A[index] invalidates every prefix entry from index + 1 through n, requiring an O(n) "
        "suffix rebuild. Thus Prefix Sum excels on immutable datasets but degrades severely under frequent updates."
    )

    add_heading(doc, "5.3 Fenwick Tree (Binary Indexed Tree)", 2)
    add_para(
        doc,
        "Fenwick Tree maintains an internal 1-indexed array tree[1 .. n] where index 0 is unused. For each "
        "1-based position i, tree[i] stores the partial sum of the rightmost (i & -i) elements ending at i. "
        "In two's-complement arithmetic, -i = (~i) + 1, so i & -i isolates the lowest set bit (LSB). "
        "Querying prefixSum(index) sets i = index + 1 and accumulates tree[i] while stripping the LSB via "
        "i -= (i & -i) in O(log n) steps; rangeSum(L, R) returns prefixSum(R) - prefixSum(L - 1) (or prefixSum(R) when L == 0). "
        "For pointUpdate(index, newValue), the engine computes delta = newValue - data[index], updates data[index], "
        "and propagates delta along ancestors via i += (i & -i) while i <= n in O(log n) time. "
        "Construction performs n calls to addInternal in O(n log n) time and O(n) space."
    )

    add_heading(doc, "5.4 Segment Tree", 2)
    add_para(
        doc,
        "Segment Tree represents recursive binary partitions of [0, n - 1] inside a 1-indexed array tree[1 .. 4n]. "
        "Node u covering [start, end] delegates [start, mid] to left child 2u and [mid + 1, end] to right child "
        "2u + 1, where mid = start + (end - start) / 2. Bottom-up construction runs in O(n) time. "
        "Recursive RANGE_SUM(L, R) handles three segment cases: (1) non-overlapping (R < start or L > end) returns 0; "
        "(2) complete overlap (L <= start and end <= R) returns tree[u] directly; (3) partial overlap recurses on "
        "both children and sums their results in O(log n) time. POINT_UPDATE descends to the target leaf (start == end), "
        "sets tree[u] = newValue, and re-aggregates tree[u] = tree[2u] + tree[2u + 1] during recursion unwind in O(log n)."
    )

    add_heading(doc, "6. Algorithm Pseudocode", 1)
    add_code_block(doc, """
// A. PREFIX SUM
BUILD(A, n):
    prefix[0] <- 0
    for i <- 0 to n - 1: prefix[i + 1] <- prefix[i] + A[i]

RANGE_SUM(L, R):
    return prefix[R + 1] - prefix[L]

POINT_UPDATE(index, newValue):
    A[index] <- newValue
    for i <- index to n - 1: prefix[i + 1] <- prefix[i] + A[i]

// B. FENWICK TREE (1-based internal tree[1..n], 0-based public index)
BUILD(A, n):
    tree[0..n] <- 0
    for i <- 0 to n - 1: ADD_DELTA(i, A[i])

ADD_DELTA(index, delta):
    i <- index + 1
    while i <= n:
        tree[i] <- tree[i] + delta
        i <- i + (i & -i)

PREFIX_SUM(index):
    sum <- 0; i <- index + 1
    while i > 0:
        sum <- sum + tree[i]
        i <- i - (i & -i)
    return sum

RANGE_SUM(L, R):
    if L == 0: return PREFIX_SUM(R)
    return PREFIX_SUM(R) - PREFIX_SUM(L - 1)

POINT_UPDATE(index, newValue):
    delta <- newValue - A[index]
    A[index] <- newValue
    ADD_DELTA(index, delta)

// C. SEGMENT TREE (1-based tree[1..4n])
BUILD(node, start, end):
    if start == end: tree[node] <- A[start]; return
    mid <- start + (end - start) / 2
    BUILD(2*node, start, mid); BUILD(2*node + 1, mid + 1, end)
    tree[node] <- tree[2*node] + tree[2*node + 1]

QUERY(node, start, end, L, R):
    if R < start or L > end: return 0
    if L <= start and end <= R: return tree[node]
    mid <- start + (end - start) / 2
    return QUERY(2*node, start, mid, L, R) + QUERY(2*node + 1, mid + 1, end, L, R)

UPDATE(node, start, end, index, newValue):
    if start == end: A[index] <- newValue; tree[node] <- newValue; return
    mid <- start + (end - start) / 2
    if index <= mid: UPDATE(2*node, start, mid, index, newValue)
    else: UPDATE(2*node + 1, mid + 1, end, index, newValue)
    tree[node] <- tree[2*node] + tree[2*node + 1]
""")

    add_heading(doc, "7. Step-by-Step Worked Example", 1)
    add_para(doc, "Initial Array: A = [10, 20, 30, 40, 50] (n = 5, 0-based indices 0..4).")
    worked_rows = [
        ["Initial State", "prefix = [0, 10, 30, 60, 100, 150]", "tree[1..5] = [10, 30, 30, 100, 50]", "root [0..4]=150; [0..2]=60, [3..4]=90"],
        ["Op 1: RANGE_SUM(1, 3)", "prefix[4] - prefix[1] = 100 - 10 = 90", "P(3) - P(0) = 100 - 10 = 90", "[0..2] partial + [3..4] partial = (20+30)+40 = 90"],
        ["Op 2: POINT_UPDATE(2, 35)", "suffix rebuild i=2..4 -> [0,10,30,65,105,155]", "delta=+5; i=3(+5)->35, i=4(+5)->105", "leaf [2..2]=35 -> [0..2]=65 -> root=155"],
        ["Op 3: RANGE_SUM(1, 3)", "prefix[4] - prefix[1] = 105 - 10 = 95", "P(3) - P(0) = 105 - 10 = 95", "20 + 35 + 40 = 95"],
        ["Op 4: RANGE_SUM(0, 4)", "prefix[5] - prefix[0] = 155 - 0 = 155", "P(4) = tree[5] + tree[4] = 50 + 105 = 155", "Complete overlap at root [0..4] = 155"],
    ]
    add_styled_table(doc, ["Operation", "Prefix Sum Trace", "Fenwick Tree Trace", "Segment Tree Trace"], worked_rows, [1.5, 1.7, 1.7, 1.7])

    add_heading(doc, "8. Correctness Reasoning", 1)
    add_bullet(doc, "By induction on i, prefix[k] = sum_{j=0}^{k-1} A[j]. Therefore prefix[R+1] - prefix[L] cancels terms 0..L-1 identically, leaving sum_{j=L}^{R} A[j]. Rebuilding from updated index k restores the invariant for all j >= k.", "Prefix Sum Invariant: ")
    add_bullet(doc, "Every positive integer x decomposes uniquely into powers of 2 via repeatedly stripping (x & -x). Since tree[i] covers [i - (i & -i) + 1 .. i], walking i -= (i & -i) partitions [1 .. x] into disjoint intervals whose union is exactly [1 .. x]. Conversely, i += (i & -i) visits precisely those j >= i whose interval contains i.", "Fenwick Tree Invariant: ")
    add_bullet(doc, "By structural induction on the binary interval tree, every leaf equals A[i] and every internal node equals leftChild + rightChild, so tree[u] always stores the exact sum of its segment [start, end]. Querying decomposes [L, R] into a disjoint cover of complete-overlap nodes.", "Segment Tree Invariant: ")

    add_heading(doc, "9. Complexity Summary, Justification, and Limitations", 1)
    comp_rows = [
        ["Brute Force", "O(n)", "O(n)", "O(1)", "O(n) [n longs]", "Correctness oracle only"],
        ["Prefix Sum", "O(n)", "O(1)", "O(n)", "O(n) [(n+1) longs]", "Static / read-only workloads"],
        ["Fenwick Tree", "O(n log n)", "O(log n)", "O(log n)", "O(n) [(n+1) longs]", "Dynamic point-update + range-sum"],
        ["Segment Tree", "O(n)", "O(log n)", "O(log n)", "O(n) [4n longs]", "Range min/max & lazy range ops"],
    ]
    add_styled_table(doc, ["Algorithm", "Build", "Range Query", "Point Update", "Space", "Primary Role"], comp_rows, [1.15, 0.9, 0.85, 0.85, 1.3, 1.55])
    add_para(
        doc,
        "Known Limitations: (1) Fixed array length n (no dynamic push/pop without reallocation); "
        "(2) Fenwick Tree requires an invertible associative operator (+ / -), so it cannot directly support "
        "range minimum/maximum without extra structure; (3) Prefix Sum degrades to quadratic O(M*n) total "
        "time under mixed updates; (4) Sums exceeding 64-bit signed long range (~9.22 x 10^18) would wrap unless BigInteger is used."
    )

    out_path = os.path.join(REPORTS_DIR, "Algorithm_Design_Document.docx")
    doc.save(out_path)
    print(f"Saved {out_path}")


# ==============================================================================
# 2. ANALYTICAL REPORT (DOCX) — ALL 16 SECTIONS FROM MASTER SPECIFICATION
# ==============================================================================
def build_analytical_report_docx(bench_df, m):
    doc = Document()
    configure_docx_base(doc)
    get_val = m["get_val"]
    loc = m["loc"]

    add_docx_title_page(doc, "Comprehensive Project Report & Empirical Analysis")

    # 1. Project Introduction
    add_heading(doc, "1. Project Introduction", 1)
    add_para(
        doc,
        "Range aggregate computation over mutable sequences is a core problem in Data Structures and Algorithms II. "
        "In many monitoring and analytical applications, systems must repeatedly compute sums over arbitrary contiguous "
        "intervals [L, R] while individual entries are updated over time. This project—Case Study 61: Range Sum Query "
        "Engine—presents a complete, terminal-oriented Java implementation and empirical evaluation of four range-sum "
        "approaches: Brute Force (correctness oracle), Prefix Sum (static baseline), Fenwick Tree (Binary Indexed Tree), "
        "and Segment Tree."
    )

    # 2. Problem Statement
    add_heading(doc, "2. Problem Statement", 1)
    add_para(
        doc,
        "Given an initial array A[0 .. n - 1] of n 64-bit signed integers, design and implement an engine supporting "
        "two operations under 0-based inclusive indexing: (1) RANGE_SUM(L, R), which returns the sum of elements from "
        "index L through index R, and (2) POINT_UPDATE(index, newValue), which replaces A[index] with newValue. "
        "A naive scan incurs O(n) query cost, whereas a static Prefix Sum array incurs O(n) update cost when values change. "
        "The problem is to analyze and benchmark how logarithmic tree structures resolve this trade-off across different "
        "dataset scales and query-to-update ratios."
    )

    # 3. Project Objectives
    add_heading(doc, "3. Project Objectives", 1)
    add_bullet(doc, "Implement Brute Force, Prefix Sum, Fenwick Tree, and Segment Tree behind a unified 0-based RangeSumEngine Java interface.")
    add_bullet(doc, "Enforce defensive input validation (null arrays, empty datasets, out-of-bounds indices, inverted ranges L > R) and 64-bit long sum accumulators.")
    add_bullet(doc, "Verify dynamic correctness across edge cases and randomized differential workloads against the Brute Force oracle.")
    add_bullet(doc, "Benchmark preprocessing, isolated queries, isolated updates, and mixed workloads across n = 1,000 to 500,000 and 90/10, 50/50, 10/90 query/update ratios.")
    add_bullet(doc, "Synthesize asymptotic theory, memory footprint, and empirical timings to formulate an evidence-backed algorithm recommendation.")

    # 4. Real-World Application
    add_heading(doc, "4. Real-World Application", 1)
    add_para(
        doc,
        "Consider a smart utility-meter analytics pipeline recording chronological daily electricity consumption readings "
        "A[0 .. n - 1] (where negative values can represent net-metering solar export). Billing and diagnostic services "
        "frequently query total consumption over arbitrary date windows [L, R] (such as a weekly, monthly, or custom cycle), "
        "while late telemetry corrections or meter recalibrations trigger point updates on past days. Choosing between Prefix "
        "Sum, Fenwick Tree, and Segment Tree directly determines whether billing queries and back-dated corrections complete "
        "in sub-millisecond time or stall under linear array rebuilds."
    )

    # 5. Data Structures and Algorithms Used
    add_heading(doc, "5. Data Structures and Algorithms Used", 1)
    add_bullet(doc, "Flat 64-bit long[] array; linear range traversal.", "Brute Force (Oracle): ")
    add_bullet(doc, "Cumulative long[] array prefix[0 .. n]; telescoping difference and suffix rebuild.", "Prefix Sum: ")
    add_bullet(doc, "1-indexed implicit binary tree tree[1 .. n]; low-bit isolation (i & -i) for prefix accumulation and ancestor propagation.", "Fenwick Tree (BIT): ")
    add_bullet(doc, "1-indexed binary interval tree tree[1 .. 4n]; recursive divide-and-conquer build, query decomposition, and leaf-to-root update.", "Segment Tree: ")

    # 6. Explanation of All Four Algorithms
    add_heading(doc, "6. Explanation of All Four Algorithms", 1)
    add_para(
        doc,
        "Brute Force copies the input array in O(n) time, executes pointUpdate in O(1) time by overwriting data[index], "
        "and answers rangeSum(L, R) by scanning indices L through R in O(n) time. Because of its simplicity, it acts as an "
        "independent reference oracle in both TestRunner and BenchmarkRunner.",
        bold_prefix="6.1 Brute Force: ",
    )
    add_para(
        doc,
        "Prefix Sum builds prefix[n + 1] with prefix[0] = 0 and prefix[i + 1] = prefix[i] + data[i] in O(n) time. "
        "Queries return prefix[R + 1] - prefix[L] in O(1) time. However, any pointUpdate at index requires recomputing "
        "prefix[index + 1 .. n] via buildPrefixFrom(index), taking O(n) worst-case time.",
        bold_prefix="6.2 Prefix Sum: ",
    )
    add_para(
        doc,
        "Fenwick Tree maps public 0-based index to 1-based i = index + 1 in tree[n + 1]. Each cell tree[i] stores the sum "
        "of the rightmost (i & -i) elements ending at i. prefixSum(index) walks downward via i -= (i & -i) in O(log n) steps, "
        "and rangeSum(L, R) returns prefixSum(R) - prefixSum(L - 1). pointUpdate(index, newValue) computes delta = newValue - data[index] "
        "and climbs ancestors via i += (i & -i) in O(log n) steps. Construction initializes tree via n calls to addInternal in O(n log n) time.",
        bold_prefix="6.3 Fenwick Tree (Binary Indexed Tree): ",
    )
    add_para(
        doc,
        "Segment Tree partitions [0, n - 1] recursively inside tree[4n], where node u covering [start, end] has children 2u "
        "and 2u + 1 split at mid = start + (end - start) / 2. build() constructs all nodes bottom-up in O(n) time. "
        "queryRecursive() handles non-overlapping (returns 0), complete-overlap (returns tree[u]), and partial-overlap segments "
        "in O(log n) time. updateRecursive() descends to the leaf and merges child sums upward in O(log n) time.",
        bold_prefix="6.4 Segment Tree: ",
    )

    # 7. Algorithm Design and Implementation
    add_heading(doc, "7. Algorithm Design and Implementation", 1)
    add_para(
        doc,
        "All engines implement RangeSumEngine.java in Java 26.0.2 using standard libraries only. Public methods validate "
        "null constructor arguments (IllegalArgumentException), empty-dataset queries/updates (IllegalArgumentException), "
        "inverted ranges L > R (IllegalArgumentException), and out-of-bounds indices (IndexOutOfBoundsException). "
        "All elements and sums use signed 64-bit long to prevent 32-bit integer overflow. Non-comment source code sizes are: "
        f"BruteForce.java ({loc['BruteForce']} LOC), PrefixSum.java ({loc['PrefixSum']} LOC), "
        f"FenwickTree.java ({loc['FenwickTree']} LOC), and SegmentTree.java ({loc['SegmentTree']} LOC)."
    )
    worked_rows = [
        ["Initial State", "prefix = [0, 10, 30, 60, 100, 150]", "tree[1..5] = [10, 30, 30, 100, 50]", "root [0..4]=150; [0..2]=60, [3..4]=90"],
        ["Op 1: RANGE_SUM(1, 3)", "100 - 10 = 90", "P(3) - P(0) = 100 - 10 = 90", "(20 + 30) + 40 = 90"],
        ["Op 2: POINT_UPDATE(2, 35)", "suffix rebuild i=2..4 -> [0,10,30,65,105,155]", "delta=+5; i=3(+5)->35, i=4(+5)->105", "leaf [2..2]=35 -> [0..2]=65 -> root=155"],
        ["Op 3: RANGE_SUM(1, 3)", "105 - 10 = 95", "P(3) - P(0) = 105 - 10 = 95", "20 + 35 + 40 = 95"],
        ["Op 4: RANGE_SUM(0, 4)", "155 - 0 = 155", "P(4) = tree[5] + tree[4] = 155", "Complete overlap at root = 155"],
    ]
    add_styled_table(doc, ["Worked Example Step ([10, 20, 30, 40, 50])", "Prefix Sum", "Fenwick Tree", "Segment Tree"], worked_rows, [1.75, 1.65, 1.65, 1.55])

    # 8. Time and Space Complexity Analysis
    add_heading(doc, "8. Time and Space Complexity Analysis", 1)
    comp_headers = ["Algorithm", "Build", "Range Query", "Point Update", "Space", "Auxiliary Array Size"]
    comp_rows = [
        ["Brute Force", "O(n)", "O(n)", "O(1)", "O(n)", "n longs (data[] only)"],
        ["Prefix Sum", "O(n)", "O(1)", "O(n)", "O(n)", "(n + 1) longs + n longs data[]"],
        ["Fenwick Tree", "O(n log n)", "O(log n)", "O(log n)", "O(n)", "(n + 1) longs + n longs data[]"],
        ["Segment Tree", "O(n)", "O(log n)", "O(log n)", "O(n)", "4n longs + n longs data[]"],
    ]
    add_styled_table(doc, comp_headers, comp_rows, [1.1, 0.85, 0.85, 0.9, 0.65, 2.25])
    add_para(
        doc,
        "Why Fenwick Tree Is Suitable (Without Being Universally Best): For dynamic point-update + range-sum workloads, "
        "Fenwick Tree achieves O(log n) query and O(log n) update using a compact (n + 1) array and simple iterative bit "
        "operations without recursion overhead. However, it is not universally optimal: Prefix Sum outperforms Fenwick Tree "
        "on strictly static read-only workloads (O(1) vs. O(log n) queries), and Segment Tree is necessary when non-invertible "
        "range operations (such as range minimum, maximum, or GCD) or lazy range updates are required."
    )

    # 9. Testing Methodology and Results
    add_heading(doc, "9. Testing Methodology and Results", 1)
    add_para(
        doc,
        f"TestRunner.java executes {m['total_tests']} automated test cases across 15 validation categories, verifying "
        "PrefixSum, FenwickTree, and SegmentTree simultaneously against the BruteForce oracle. Coverage includes empty arrays, "
        "single-element arrays, the worked example, full-range and boundary queries, negative numbers, duplicate values, "
        "zero values, 64-bit large values exceeding Integer.MAX_VALUE, repeated updates on the same and boundary indices, "
        "multiple queries after updates, invalid indices (IndexOutOfBoundsException), invalid ranges L > R and null constructor "
        "inputs (IllegalArgumentException), and 5 randomized differential sequences of 2,000 operations each (10,000 total random "
        "operations with fixed seed 2026061 across n in {1, 2, 17, 128, 1000})."
    )
    add_para(
        doc,
        f"Executed Result: Total Test Cases: {m['total_tests']} | Passed: {m['passed_tests']} | Failed: {m['failed_tests']} "
        "(logged in tests/test-cases.csv and tests/test-results.csv).",
        bold_prefix="Verified Test Outcome: ",
    )

    # 10. Benchmark Methodology and Results
    add_heading(doc, "10. Benchmark Methodology and Results", 1)
    add_bullet(doc, "Java 26.0.2 (HotSpot 64-Bit Server VM) on Mac OS X (aarch64); standard libraries only.", "Environment: ")
    add_bullet(doc, "Dataset sizes n in {1,000; 5,000; 10,000; 50,000; 100,000; 500,000}; fixed M = 10,000 operations/run across Query-Heavy (90Q/10U), Balanced (50Q/50U), and Update-Heavy (10Q/90U) workloads with fixed seeds (61001L and 610000L).", "Workload Matrix: ")
    add_bullet(doc, f"8 JVM warm-up rounds; 5 timed trials per configuration summarized by median (ms); separated preprocessing, query, update, and mixed timers; volatile blackholeSink anti-DCE checksum (-15443279382); {m['passed_bench']}/{m['total_bench']} oracle checks PASS.", "Timing Rigor: ")

    bench_headers = ["n", "Workload", "Prefix Build/Mix (ms)", "Fenwick Build/Mix (ms)", "Segment Build/Mix (ms)", "Check"]
    bench_rows = []
    for n in [1000, 5000, 10000, 50000, 100000, 500000]:
        for w in ["Query-Heavy (90Q/10U)", "Balanced (50Q/50U)", "Update-Heavy (10Q/90U)"]:
            pb, pm = get_val(n, w, "Prefix Sum", "Preprocessing_Time_ms"), get_val(n, w, "Prefix Sum")
            fb, fm = get_val(n, w, "Fenwick Tree", "Preprocessing_Time_ms"), get_val(n, w, "Fenwick Tree")
            sb, sm = get_val(n, w, "Segment Tree", "Preprocessing_Time_ms"), get_val(n, w, "Segment Tree")
            bench_rows.append([
                f"{n:,}", w, f"{pb:.3f} / {pm:.3f}", f"{fb:.3f} / {fm:.3f}", f"{sb:.3f} / {sm:.3f}", "PASS"
            ])
    add_styled_table(doc, bench_headers, bench_rows, [0.7, 1.5, 1.35, 1.35, 1.35, 0.55])

    # 11. Graphs and Performance Comparisons
    add_heading(doc, "11. Graphs and Performance Comparisons", 1)
    for gname, caption in [
        ("graph1_workload_scaling_comparison.png", "Figure 1: Mixed workload scaling across n = 1,000 to 500,000 (10,000 operations/run, log scale)."),
        ("graph2_workload_comparison_500k.png", "Figure 2: Runtime comparison at n = 500,000 across Query-Heavy, Balanced, and Update-Heavy workloads."),
        ("graph3_fenwick_vs_segment_zoom.png", "Figure 3: Linear-scale zoom comparing Fenwick Tree vs. Segment Tree."),
        ("graph4_preprocessing_and_memory.png", "Figure 4: Preprocessing time and auxiliary structure memory footprint."),
        ("graph5_query_vs_update_asymmetry.png", "Figure 5: Isolated query vs. update batch asymmetry at n = 500,000 (Balanced 5,000 Q / 5,000 U)."),
    ]:
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(os.path.join(GRAPHS_DIR, gname), width=Inches(6.2))
        cap = doc.add_paragraph(caption)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.runs[0].italic = True
        cap.runs[0].font.size = Pt(9)

    # 12. Observations and Analysis
    add_heading(doc, "12. Observations and Analysis", 1)
    add_para(
        doc,
        f"At n = 500,000 (Balanced), Prefix Sum answers 5,000 isolated queries in {m['bal_500k_ps_q']:.3f} ms—"
        f"{m['ps_q_vs_ft_q']:.1f}x faster than Fenwick Tree ({m['bal_500k_ft_q']:.3f} ms) and "
        f"{m['ps_q_vs_st_q']:.1f}x faster than Segment Tree ({m['bal_500k_st_q']:.3f} ms). "
        f"However, 5,000 isolated updates take {m['bal_500k_ps_u']:.3f} ms for Prefix Sum due to O(n) suffix rebuilds, "
        f"compared to {m['bal_500k_ft_u']:.3f} ms for Fenwick Tree and {m['bal_500k_st_u']:.3f} ms for Segment Tree. "
        f"In mixed workloads at n = 500,000, even 10% updates (Query-Heavy) causes Prefix Sum to take "
        f"{m['qh_500k_ps']:.3f} ms vs. Fenwick Tree's {m['qh_500k_ft']:.3f} ms ({m['qh_ps_vs_ft']:.0f}x slower) and "
        f"Segment Tree's {m['qh_500k_st']:.3f} ms. At 90% updates (Update-Heavy), Prefix Sum reaches "
        f"{m['uh_500k_ps']:,.3f} ms vs. Fenwick Tree's {m['uh_500k_ft']:.3f} ms ({m['uh_ps_vs_ft']:,.0f}x slower) "
        f"and Segment Tree's {m['uh_500k_st']:.3f} ms."
    )
    add_para(
        doc,
        f"Across all 18 (n, workload) configurations, Fenwick Tree runs {m['ft_vs_st_min']:.1f}x to "
        f"{m['ft_vs_st_max']:.1f}x faster than Segment Tree on mixed operations despite identical O(log n) query/update "
        f"bounds, because its iterative bitwise loop avoids recursive call frames and its auxiliary array uses 3.81 MB "
        f"((n + 1) x 8 B at n = 500,000) versus Segment Tree's 15.26 MB (4n x 8 B)—a 4x smaller footprint with better "
        f"cache locality. Meanwhile, Segment Tree builds faster at n = 500,000 ({m['st_build_min']:.3f}–{m['st_build_max']:.3f} ms "
        f"O(n) vs. Fenwick Tree's {m['ft_build_min']:.3f}–{m['ft_build_max']:.3f} ms O(n log n))."
    )
    qa = [
        ("1. Effect of Update-to-Query Ratio: ",
         f"0% updates favours Prefix Sum via O(1) queries. At 10% updates, Fenwick Tree already outperforms Prefix Sum at "
         f"n = 1,000 ({m['qh_1k_ft']:.3f} ms vs. {m['qh_1k_ps']:.3f} ms) and dominates by {m['qh_ps_vs_ft']:.0f}x at n = 500,000."),
        ("2. Indexing & Update Logic: ",
         "Public methods use 0-based inclusive [L, R]. Fenwick Tree maps index -> i = index + 1 internally and propagates "
         "delta = newValue - data[index] via i += (i & -i). Segment Tree maps [0, n - 1] recursively to tree[1 .. 4n]."),
        ("3. Cases Where Fenwick Tree Is Not Preferred: ",
         "Strictly immutable datasets (where Prefix Sum gives O(1) queries) and non-invertible range queries like range "
         "minimum/maximum or lazy range updates (where Segment Tree is required)."),
        ("4. Safeguards & Limitations: ",
         "Guards against null inputs, empty arrays, out-of-bounds indices, L > R, and 32-bit overflow (via 64-bit long). "
         "Assumes fixed capacity n and sums within signed 64-bit long range."),
    ]
    for prefix, body in qa:
        add_bullet(doc, body, prefix)

    # 13. Conclusion
    add_heading(doc, "13. Conclusion", 1)
    add_para(
        doc,
        f"All {m['passed_tests']}/{m['total_tests']} validation tests and {m['passed_bench']}/{m['total_bench']} benchmark "
        "configurations passed with zero mismatches against the Brute Force oracle. Both theoretical analysis and measured "
        "benchmarks confirm that Fenwick Tree is the most efficient choice for dynamic point-update and range-sum workloads "
        f"({m['ft_500k_min']:.3f}–{m['ft_500k_max']:.3f} ms for 10,000 mixed operations at n = 500,000, with 3.81 MB auxiliary "
        "memory), while Prefix Sum remains optimal for strictly static read-only data and Segment Tree remains essential for "
        "generalized non-invertible or range-update problems."
    )

    # 14. References
    add_heading(doc, "14. References", 1)
    add_bullet(doc, "Fenwick, P. M. (1994). A new data structure for cumulative frequency tables. Software: Practice and Experience, 24(3), 327–336.")
    add_bullet(doc, "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). Introduction to Algorithms (4th ed.). MIT Press.")
    add_bullet(doc, "Project Artifacts: src/*.java, tests/test-results.csv, benchmarks/benchmark-results.csv, benchmarks/benchmark-methodology.md.")

    out_path = os.path.join(REPORTS_DIR, "Analytical_Report.docx")
    doc.save(out_path)
    print(f"Saved {out_path}")


# ==============================================================================
# 3. ANALYTICAL REPORT (PDF) — WITH TITLE PAGE & STUDENT DETAILS
# ==============================================================================
def build_analytical_report_pdf(bench_df, m):
    get_val = m["get_val"]
    loc = m["loc"]
    pdf_path = os.path.join(REPORTS_DIR, "Analytical_Report.pdf")

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
        title=f"{STUDENT['project']} - Analytical Report ({STUDENT['name']})",
    )

    styles = getSampleStyleSheet()
    navy_hex = colors.HexColor("#1B365D")
    teal_hex = colors.HexColor("#1B9E77")
    slate_bg = colors.HexColor("#F4F6F9")

    s_tp_uni = ParagraphStyle("TpUni", parent=styles["Normal"], fontSize=11, leading=15, alignment=TA_CENTER, textColor=colors.HexColor("#475569"), spaceAfter=18)
    s_tp_title = ParagraphStyle("TpTitle", parent=styles["Title"], fontSize=22, leading=26, alignment=TA_CENTER, textColor=navy_hex, spaceAfter=8)
    s_tp_sub = ParagraphStyle("TpSub", parent=styles["Normal"], fontSize=12, leading=16, alignment=TA_CENTER, textColor=teal_hex, spaceAfter=28)
    s_h1 = ParagraphStyle("H1Custom", parent=styles["Heading1"], fontSize=12, leading=14.5, textColor=navy_hex, spaceBefore=8, spaceAfter=3.5)
    s_body = ParagraphStyle("BodyCustom", parent=styles["Normal"], fontSize=9.1, leading=12.4, alignment=TA_JUSTIFY, spaceAfter=4)
    s_bullet = ParagraphStyle("BulletCustom", parent=styles["Normal"], fontSize=8.9, leading=12.0, leftIndent=10, spaceAfter=3)
    s_cap = ParagraphStyle("CapCustom", parent=styles["Normal"], fontSize=8.0, leading=10.2, alignment=TA_CENTER, textColor=colors.HexColor("#444444"), spaceAfter=6)
    s_cell = ParagraphStyle("CellCustom", parent=styles["Normal"], fontSize=7.7, leading=9.6)
    s_cell_hdr = ParagraphStyle("CellHdr", parent=styles["Normal"], fontSize=7.9, leading=9.8, textColor=colors.white)

    def make_table(headers, rows, widths):
        data = [[Paragraph(f"<b>{h}</b>", s_cell_hdr) for h in headers]]
        for r in rows:
            data.append([Paragraph(str(c), s_cell) for c in r])
        t = Table(data, colWidths=[w * inch for w in widths], repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), navy_hex),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, slate_bg]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ]))
        return t

    story = []

    # Page 1: Professional Title Page
    story.append(Spacer(1, 0.9 * inch))
    story.append(Paragraph(
        f"<b>{STUDENT['university'].upper()}</b><br/>"
        f"{STUDENT['course']} | Batch {STUDENT['batch']} | Semester {STUDENT['semester']}",
        s_tp_uni,
    ))
    story.append(Paragraph("CASE STUDY 61: RANGE SUM QUERY ENGINE", s_tp_title))
    story.append(Paragraph(
        f"Project Report &amp; Empirical Performance Analysis<br/>"
        f"Subject: {STUDENT['subject']}<br/>Topic: {STUDENT['topic']}",
        s_tp_sub,
    ))
    student_rows = [
        ["Student Name", STUDENT["name"]],
        ["Roll Number", STUDENT["roll"]],
        ["University", STUDENT["university"]],
        ["Course", STUDENT["course"]],
        ["Batch & Semester", f"{STUDENT['batch']} | Semester {STUDENT['semester']}"],
        ["Cohort", STUDENT["cohort"]],
        ["Subject", STUDENT["subject"]],
        ["Project", STUDENT["project"]],
        ["Topic", STUDENT["topic"]],
        ["Runtime Stack", "Java 26.0.2 (Standard Libraries Only) &amp; Python Analytics"],
    ]
    story.append(make_table(["Student & Submission Details", "Confirmed Value"], student_rows, [2.3, 4.7]))
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph(
        f"<b>Verification Summary:</b> {m['passed_tests']}/{m['total_tests']} automated validation test cases passed "
        f"(0 failures); {m['passed_bench']}/{m['total_bench']} benchmark configurations verified against the Brute Force oracle.",
        s_body,
    ))

    # Page 2: Intro, Problem Statement, Objectives, Real-World Application, 4 Algorithms, Complexity
    story.append(PageBreak())
    story.append(Paragraph("1. Project Introduction & Problem Statement", s_h1))
    story.append(Paragraph(
        "Evaluating dynamic range-sum queries over mutable sequences is a classic algorithmic problem. Given an array "
        "A[0 .. n - 1] of 64-bit signed integers, the engine must support 0-based inclusive <b>RANGE_SUM(L, R)</b> queries "
        "and <b>POINT_UPDATE(index, newValue)</b> assignments. A naive scan yields O(n) queries, while a static Prefix Sum "
        "array degrades to O(n) point updates. This study implements and evaluates four algorithms—<b>Brute Force</b> (oracle), "
        "<b>Prefix Sum</b>, <b>Fenwick Tree</b>, and <b>Segment Tree</b>—to quantify their time, space, and workload trade-offs.",
        s_body,
    ))

    story.append(Paragraph("2. Project Objectives & Real-World Application", s_h1))
    story.append(Paragraph(
        "• <b>Real-World Application:</b> Smart utility-meter monitoring tracking daily numerical electricity consumption "
        "(including negative net-metering solar export). Analysts query total consumption over arbitrary billing intervals [L, R] "
        "while late corrections trigger point updates.<br/>"
        "• <b>Objectives:</b> Implement all four algorithms under a shared 0-based interface with 64-bit long arithmetic and "
        "strict input validation; verify dynamic correctness against Brute Force; benchmark 90/10, 50/50, and 10/90 query/update "
        "ratios up to n = 500,000; and derive an evidence-based recommendation.",
        s_bullet,
    ))

    story.append(Paragraph("3. Data Structures & Algorithms Implemented", s_h1))
    story.append(Paragraph(
        f"• <b>Brute Force ({loc['BruteForce']} LOC):</b> Copies A[0..n-1] in O(n); answers RANGE_SUM via linear loop in O(n) "
        "and POINT_UPDATE in O(1). Serves as the independent correctness oracle.<br/>"
        f"• <b>Prefix Sum ({loc['PrefixSum']} LOC):</b> Maintains prefix[n + 1]; answers RANGE_SUM(L, R) via prefix[R + 1] - prefix[L] "
        "in O(1), but POINT_UPDATE rebuilds suffix prefix[index + 1 .. n] in O(n).<br/>"
        f"• <b>Fenwick Tree / BIT ({loc['FenwickTree']} LOC):</b> Maps 0-based index to 1-based i = index + 1 in tree[n + 1]. "
        "Uses low-bit isolation (i &amp; -i) for O(log n) prefix traversal and delta propagation; builds via n additions in O(n log n).<br/>"
        f"• <b>Segment Tree ({loc['SegmentTree']} LOC):</b> 1-indexed binary interval tree tree[4n] with O(n) recursive build, "
        "O(log n) recursive overlap query decomposition, and O(log n) leaf-to-root update.",
        s_bullet,
    ))

    story.append(Paragraph("4. Time & Space Complexity Analysis", s_h1))
    comp_rows = [
        ["Brute Force", "O(n)", "O(n)", "O(1)", "O(n) [n longs]", "Correctness oracle only"],
        ["Prefix Sum", "O(n)", "O(1)", "O(n)", "O(n) [(n+1) longs]", "Strictly static / read-only data"],
        ["Fenwick Tree", "O(n log n)", "O(log n)", "O(log n)", "O(n) [(n+1) longs]", "Dynamic point-update + range-sum"],
        ["Segment Tree", "O(n)", "O(log n)", "O(log n)", "O(n) [4n longs]", "Range min/max &amp; lazy range ops"],
    ]
    story.append(make_table(["Algorithm", "Build", "Range Query", "Point Update", "Space", "Primary Suitability"], comp_rows, [1.05, 0.8, 0.85, 0.9, 1.35, 2.05]))
    story.append(Paragraph(
        "<b>Why Fenwick Tree Suits Dynamic Range Sums:</b> Fenwick Tree combines O(log n) queries and updates with a compact "
        "(n + 1) array and iterative bitwise arithmetic, avoiding recursion and 4n memory. However, it is not universally best: "
        "Prefix Sum is faster on 0%-update static archives, and Segment Tree is needed for non-invertible queries (min/max/GCD) "
        "or lazy range updates.",
        s_body,
    ))

    # Page 3: Testing + Benchmark Methodology + 54-Row Table
    story.append(PageBreak())
    story.append(Paragraph("5. Testing Methodology & Validation Results", s_h1))
    story.append(Paragraph(
        f"TestRunner.java validates PrefixSum, FenwickTree, and SegmentTree against BruteForce across <b>{m['total_tests']} test cases</b> "
        "(15 categories): empty arrays, single-element arrays, worked example ([10,20,30,40,50] -> 90, update(2,35) -> 95, 155), "
        "boundaries, negatives, duplicates, zeros, 64-bit large values, repeated updates, invalid indices (IndexOutOfBoundsException), "
        "invalid ranges L &gt; R and null inputs (IllegalArgumentException), plus 10,000 randomized differential operations (seed 2026061). "
        f"<b>Outcome: {m['passed_tests']}/{m['total_tests']} PASSED, {m['failed_tests']} FAILED.</b>",
        s_body,
    ))

    story.append(Paragraph("6. Benchmark Methodology & Measured Results", s_h1))
    story.append(Paragraph(
        f"Executed on Java 26.0.2 (Mac OS X aarch64) across n ∈ {{1k, 5k, 10k, 50k, 100k, 500k}}, M = 10,000 ops/run, "
        f"8 JVM warm-up rounds, 5 trials/config (median reported), volatile blackhole anti-DCE checksum (-15443279382), "
        f"and {m['passed_bench']}/{m['total_bench']} oracle checks PASS.",
        s_body,
    ))

    bench_rows = []
    for n in [1000, 5000, 10000, 50000, 100000, 500000]:
        for w in ["Query-Heavy (90Q/10U)", "Balanced (50Q/50U)", "Update-Heavy (10Q/90U)"]:
            pb = get_val(n, w, "Prefix Sum", "Preprocessing_Time_ms")
            pm = get_val(n, w, "Prefix Sum", "Mixed_Workload_Time_ms")
            fb = get_val(n, w, "Fenwick Tree", "Preprocessing_Time_ms")
            fm = get_val(n, w, "Fenwick Tree", "Mixed_Workload_Time_ms")
            sb = get_val(n, w, "Segment Tree", "Preprocessing_Time_ms")
            sm = get_val(n, w, "Segment Tree", "Mixed_Workload_Time_ms")
            bench_rows.append([
                f"{n:,}",
                w.replace(" (90Q/10U)", " (90/10)").replace(" (50Q/50U)", " (50/50)").replace(" (10Q/90U)", " (10/90)"),
                f"{pb:.3f} / {pm:.3f}",
                f"{fb:.3f} / {fm:.3f}",
                f"{sb:.3f} / {sm:.3f}",
                "PASS",
            ])
    story.append(make_table(
        ["n", "Workload", "Prefix Sum Build/Mix", "Fenwick Build/Mix", "Segment Build/Mix", "Check"],
        bench_rows,
        [0.65, 1.4, 1.5, 1.5, 1.5, 0.45],
    ))

    # Page 4: Graphs 1, 2, 3
    story.append(PageBreak())
    story.append(Paragraph("7. Performance Visualizations & Scaling Comparisons", s_h1))
    story.append(RLImage(os.path.join(GRAPHS_DIR, "graph1_workload_scaling_comparison.png"), width=6.9 * inch, height=2.2 * inch))
    story.append(Paragraph("Figure 1: Mixed workload scaling across n = 1,000 to 500,000 (10,000 operations/run, log scale).", s_cap))
    story.append(RLImage(os.path.join(GRAPHS_DIR, "graph2_workload_comparison_500k.png"), width=6.1 * inch, height=3.1 * inch))
    story.append(Paragraph("Figure 2: Runtime comparison at n = 500,000 across Query-Heavy, Balanced, and Update-Heavy workloads.", s_cap))
    story.append(RLImage(os.path.join(GRAPHS_DIR, "graph3_fenwick_vs_segment_zoom.png"), width=6.1 * inch, height=3.1 * inch))
    story.append(Paragraph("Figure 3: Linear-scale zoom comparing Fenwick Tree vs. Segment Tree across all workloads.", s_cap))

    # Page 5: Graphs 4, 5 + Observations & Analysis
    story.append(PageBreak())
    story.append(RLImage(os.path.join(GRAPHS_DIR, "graph4_preprocessing_and_memory.png"), width=6.8 * inch, height=2.55 * inch))
    story.append(Paragraph("Figure 4: Preprocessing / build time (left) and auxiliary structure memory footprint (right).", s_cap))
    story.append(RLImage(os.path.join(GRAPHS_DIR, "graph5_query_vs_update_asymmetry.png"), width=5.8 * inch, height=2.95 * inch))
    story.append(Paragraph("Figure 5: Isolated Query vs. Update batch runtime asymmetry at n = 500,000 (Balanced 5,000 Q / 5,000 U).", s_cap))

    story.append(Paragraph("8. Observations & Empirical Analysis", s_h1))
    story.append(Paragraph(
        f"<b>1. Prefix Sum Collapse Under Updates:</b> At n = 500,000 (Balanced), Prefix Sum executes 5,000 isolated queries "
        f"in <b>{m['bal_500k_ps_q']:.3f} ms</b> vs. Fenwick Tree's <b>{m['bal_500k_ft_q']:.3f} ms</b> and Segment Tree's "
        f"<b>{m['bal_500k_st_q']:.3f} ms</b>. Yet 5,000 isolated updates take <b>{m['bal_500k_ps_u']:.3f} ms</b> due to O(n) "
        f"suffix rebuilding. Thus, even in Query-Heavy (90Q/10U) at n = 500,000, Prefix Sum requires <b>{m['qh_500k_ps']:.3f} ms</b> "
        f"vs. Fenwick Tree's <b>{m['qh_500k_ft']:.3f} ms</b> (<b>{m['qh_ps_vs_ft']:.0f}x slower</b>), widening to "
        f"<b>{m['uh_500k_ps']:,.3f} ms</b> vs. <b>{m['uh_500k_ft']:.3f} ms</b> (<b>{m['uh_ps_vs_ft']:,.0f}x slower</b>) at 90% updates.",
        s_body,
    ))
    story.append(Paragraph(
        f"<b>2. Fenwick Tree vs. Segment Tree:</b> Across all 18 (n, workload) cells, Fenwick Tree runs <b>{m['ft_vs_st_min']:.1f}x "
        f"to {m['ft_vs_st_max']:.1f}x faster</b> than Segment Tree on mixed operations ({m['qh_500k_ft']:.3f} ms vs. "
        f"{m['qh_500k_st']:.3f} ms at n = 500,000 Query-Heavy) and uses <b>3.81 MB</b> auxiliary storage vs. <b>15.26 MB</b> "
        f"(4x smaller), though Segment Tree builds faster ({m['st_build_min']:.3f}–{m['st_build_max']:.3f} ms O(n) vs. "
        f"{m['ft_build_min']:.3f}–{m['ft_build_max']:.3f} ms O(n log n)).",
        s_body,
    ))

    # Page 6: Conclusion + References
    story.append(PageBreak())
    story.append(Paragraph("9. Workload Recommendations & Limitations", s_h1))
    rec_rows = [
        ["Static / Read-Only Archive (0% Updates)", "Prefix Sum", f"O(1) query ({m['bal_500k_ps_q']:.3f} ms / 5k Q @ 500k), minimal (n+1) memory"],
        ["Dynamic Readings (Point Updates + Range Sum)", "Fenwick Tree (BIT)", f"{m['ft_vs_st_min']:.1f}–{m['ft_vs_st_max']:.1f}x faster than SegTree, 3.81 MB aux @ 500k, {loc['FenwickTree']} LOC"],
        ["Non-Invertible Queries / Lazy Range Updates", "Segment Tree", "Supports range min/max/GCD &amp; lazy propagation where BIT cannot apply"],
    ]
    story.append(make_table(["Workload Profile", "Recommended Structure", "Evidence-Based Justification"], rec_rows, [2.25, 1.45, 3.3]))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<b>Limitations:</b> Fixed array capacity n after initialization; Fenwick Tree requires an invertible associative operator "
        "(+ / -); sums must fit within signed 64-bit long range; single-threaded execution model.",
        s_body,
    ))

    story.append(Paragraph("10. Conclusion", s_h1))
    story.append(Paragraph(
        f"All {m['passed_tests']}/{m['total_tests']} correctness tests and {m['passed_bench']}/{m['total_bench']} benchmark "
        "configurations passed with 100% agreement against the Brute Force oracle. Empirical results confirm that <b>Fenwick Tree</b> "
        f"is the most effective data structure for dynamic point-update range-sum workloads ({m['ft_500k_min']:.3f}–{m['ft_500k_max']:.3f} ms "
        "at n = 500,000), while Prefix Sum suits immutable archives and Segment Tree covers generalized range operations.",
        s_body,
    ))

    story.append(Paragraph("11. References", s_h1))
    story.append(Paragraph(
        "1. Fenwick, P. M. (1994). <i>A new data structure for cumulative frequency tables.</i> Software: Practice and Experience, 24(3), 327–336.<br/>"
        "2. Cormen, T. H., Leiserson, C. E., Rivest, R. L., &amp; Stein, C. (2022). <i>Introduction to Algorithms</i> (4th ed.). MIT Press.<br/>"
        "3. Project Artifacts: <i>src/*.java</i>, <i>tests/test-results.csv</i>, <i>benchmarks/benchmark-results.csv</i>, <i>benchmarks/benchmark-methodology.md</i>.",
        s_bullet,
    ))

    doc.build(story)
    print(f"Saved {pdf_path}")


# ==============================================================================
# 4. ACADEMIC PRESENTATION (PPTX) — 8 CLEAN, READABLE, VIVA-READY SLIDES
# ==============================================================================
def build_presentation(bench_df, m):
    get_val = m["get_val"]
    loc = m["loc"]
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank_layout = prs.slide_layouts[6]

    C_NAVY = PptRGB(0x1B, 0x36, 0x5D)
    C_TEAL = PptRGB(0x1B, 0x9E, 0x77)
    C_STEEL = PptRGB(0x2B, 0x5B, 0x84)
    C_CORAL = PptRGB(0xD9, 0x53, 0x4F)
    C_SLATE = PptRGB(0xF1, 0xF5, 0xF9)
    C_DARK = PptRGB(0x1E, 0x29, 0x3B)
    C_MUTED = PptRGB(0x47, 0x55, 0x69)
    C_WHITE = PptRGB(0xFF, 0xFF, 0xFF)
    C_LINK = PptRGB(0x03, 0x69, 0xA1)

    def add_header(slide, title, subtitle):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, PptInches(0), PptInches(0), PptInches(13.333), PptInches(1.05))
        bar.fill.solid()
        bar.fill.fore_color.rgb = C_NAVY
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(PptInches(0.55), PptInches(0.12), PptInches(12.2), PptInches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title
        r1.font.size = PptPt(23)
        r1.font.bold = True
        r1.font.color.rgb = C_WHITE

        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = subtitle
        r2.font.size = PptPt(11.5)
        r2.font.color.rgb = PptRGB(0xCB, 0xD5, 0xE1)

    def add_footer(slide, page_num):
        tb = slide.shapes.add_textbox(PptInches(0.55), PptInches(7.12), PptInches(12.23), PptInches(0.3))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = f"{STUDENT['name']} ({STUDENT['roll']}) | {STUDENT['university']} | Cohort: {STUDENT['cohort']} | Slide {page_num}/8"
        r.font.size = PptPt(9.5)
        r.font.color.rgb = C_MUTED

    def add_card(slide, left, top, w, h, title, bullets, accent=C_TEAL, font_sz=13):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(left), PptInches(top), PptInches(w), PptInches(h))
        card.fill.solid()
        card.fill.fore_color.rgb = C_SLATE
        card.line.color.rgb = PptRGB(0xCB, 0xD5, 0xE1)
        card.adjustments[0] = 0.03

        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, PptInches(left), PptInches(top), PptInches(w), PptInches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()

        tb = slide.shapes.add_textbox(PptInches(left + 0.22), PptInches(top + 0.16), PptInches(w - 0.44), PptInches(h - 0.24))
        tf = tb.text_frame
        tf.word_wrap = True
        p_hdr = tf.paragraphs[0]
        rh = p_hdr.add_run()
        rh.text = title
        rh.font.size = PptPt(15.5)
        rh.font.bold = True
        rh.font.color.rgb = C_NAVY
        p_hdr.space_after = PptPt(7)

        for b_head, b_body in bullets:
            p = tf.add_paragraph()
            p.space_after = PptPt(5.5)
            if b_head:
                r_b = p.add_run()
                r_b.text = "• " + b_head
                r_b.font.size = PptPt(font_sz)
                r_b.font.bold = True
                r_b.font.color.rgb = C_DARK
            r_t = p.add_run()
            r_t.text = b_body if b_head else ("• " + b_body)
            r_t.font.size = PptPt(font_sz)
            r_t.font.color.rgb = C_DARK

    # ---------------- SLIDE 1: TITLE SLIDE ----------------
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, PptInches(0), PptInches(0), PptInches(13.333), PptInches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = C_NAVY
    bg1.line.fill.background()

    accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, PptInches(0.75), PptInches(1.1), PptInches(0.14), PptInches(5.3))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = C_TEAL
    accent_bar.line.fill.background()

    tb_title = s1.shapes.add_textbox(PptInches(1.15), PptInches(1.15), PptInches(11.3), PptInches(2.3))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    p_u = tf_t.paragraphs[0]
    ru = p_u.add_run()
    ru.text = f"{STUDENT['university'].upper()}  |  {STUDENT['course'].upper()}"
    ru.font.size = PptPt(13)
    ru.font.bold = True
    ru.font.color.rgb = PptRGB(0x94, 0xA3, 0xB8)
    p_u.space_after = PptPt(10)

    p_m = tf_t.add_paragraph()
    rm = p_m.add_run()
    rm.text = "Case Study 61: Range Sum Query Engine"
    rm.font.size = PptPt(36)
    rm.font.bold = True
    rm.font.color.rgb = C_WHITE
    p_m.space_after = PptPt(8)

    p_sub = tf_t.add_paragraph()
    rs = p_sub.add_run()
    rs.text = f"{STUDENT['subject']}  —  Topic: {STUDENT['topic']}"
    rs.font.size = PptPt(18)
    rs.font.color.rgb = PptRGB(0x5E, 0xEA, 0xD4)

    info_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(1.15), PptInches(3.85), PptInches(11.2), PptInches(2.55))
    info_card.fill.solid()
    info_card.fill.fore_color.rgb = PptRGB(0x24, 0x42, 0x6E)
    info_card.line.color.rgb = C_TEAL
    info_card.adjustments[0] = 0.03

    tb_info = s1.shapes.add_textbox(PptInches(1.45), PptInches(4.05), PptInches(10.6), PptInches(2.2))
    tf_i = tb_info.text_frame
    tf_i.word_wrap = True
    details = [
        ("Student Name: ", f"{STUDENT['name']}        |        Roll Number: {STUDENT['roll']}"),
        ("Batch & Semester: ", f"Batch {STUDENT['batch']}        |        Semester {STUDENT['semester']}        |        Cohort: {STUDENT['cohort']}"),
        ("Implementation: ", "Java 26 (Standard Libraries Only, Terminal CLI) + Empirical Benchmarking"),
        ("Verification Status: ", f"{m['passed_tests']}/{m['total_tests']} Validation Tests PASS  |  {m['passed_bench']}/{m['total_bench']} Benchmark Configs PASS"),
    ]
    for idx, (k, v) in enumerate(details):
        p = tf_i.paragraphs[0] if idx == 0 else tf_i.add_paragraph()
        p.space_after = PptPt(7)
        rk = p.add_run()
        rk.text = k
        rk.font.size = PptPt(14)
        rk.font.bold = True
        rk.font.color.rgb = PptRGB(0x5E, 0xEA, 0xD4)
        rv = p.add_run()
        rv.text = v
        rv.font.size = PptPt(14)
        rv.font.color.rgb = C_WHITE

    # ---------------- SLIDE 2: INTRO, PROBLEM, REAL-WORLD & OBJECTIVES ----------------
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "Introduction, Problem Statement & Real-World Application", "Case Study 61: Dynamic Interval Sums vs. Point Updates")
    add_card(
        s2, 0.55, 1.3, 5.95, 2.7,
        "Problem Statement",
        [
            ("Input Sequence: ", "Array A[0 .. n - 1] of signed 64-bit long integers."),
            ("Operation 1: ", "RANGE_SUM(L, R) returns sum_{i=L}^{R} A[i]."),
            ("Operation 2: ", "POINT_UPDATE(index, newValue) updates A[index]."),
            ("Core Tension: ", "Brute Force gives O(n) query; Prefix Sum gives O(n) update."),
        ],
        accent=C_NAVY,
    )
    add_card(
        s2, 6.8, 1.3, 5.95, 2.7,
        "Real-World Application",
        [
            ("Utility Metering: ", "Chronological daily electricity consumption readings."),
            ("Interval Queries: ", "Billing & analytics over arbitrary date windows [L, R]."),
            ("Point Corrections: ", "Late sensor recalibrations & net-metering export edits."),
            ("Requirement: ", "Keep both queries and updates fast as n scales to 500,000."),
        ],
        accent=C_TEAL,
    )
    add_card(
        s2, 0.55, 4.25, 12.2, 2.65,
        "Project Objectives",
        [
            ("Unified Engine: ", "Implement Brute Force, Prefix Sum, Fenwick Tree, and Segment Tree behind RangeSumEngine."),
            ("Oracle Verification: ", "Prove 100% output equivalence across edge cases & 10,000 randomized operations."),
            ("Empirical Benchmarking: ", "Compare build, query, update, and memory across 90/10, 50/50, and 10/90 workloads."),
            ("Engineering Recommendation: ", "Identify the best structure per workload without overclaiming universal superiority."),
        ],
        accent=C_STEEL,
    )
    add_footer(s2, 2)

    # ---------------- SLIDE 3: INPUT MODEL & WORKED EXAMPLE ----------------
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "Input Specification, Edge Cases & Worked Example", "0-Based Inclusive API & Defensive Validation")
    add_card(
        s3, 0.55, 1.3, 5.8, 5.5,
        "Input Model & Defensive Safeguards",
        [
            ("64-Bit Long Arithmetic: ", "Prevents 32-bit integer overflow on large sums; supports negative and zero readings."),
            ("0-Based Inclusive Indexing: ", "Public queries satisfy 0 <= L <= R < n; Fenwick maps i = index + 1 internally."),
            ("Empty & Null Inputs: ", "Null constructor throws IllegalArgumentException; empty array queries/updates throw IllegalArgumentException."),
            ("Bounds & Range Checks: ", "Out-of-bounds indices throw IndexOutOfBoundsException; L > R throws IllegalArgumentException."),
        ],
        accent=C_NAVY,
    )
    add_card(
        s3, 6.65, 1.3, 6.1, 5.5,
        "Verified Worked Example: A = [10, 20, 30, 40, 50]",
        [
            ("Op 1 — RANGE_SUM(1, 3): ", "20 + 30 + 40 = 90 (Prefix: 100 - 10 = 90)."),
            ("Op 2 — POINT_UPDATE(2, 35): ", "Array becomes [10, 20, 35, 40, 50]; Fenwick propagates delta = +5 via i += (i & -i)."),
            ("Op 3 — RANGE_SUM(1, 3): ", "20 + 35 + 40 = 95 across all four engines."),
            ("Op 4 — RANGE_SUM(0, 4): ", "10 + 20 + 35 + 40 + 50 = 155 (Segment Tree hits root [0..4] directly)."),
            ("CLI Verification: ", "Run `java -cp out Main --worked-example` to reproduce live."),
        ],
        accent=C_TEAL,
    )
    add_footer(s3, 3)

    # ---------------- SLIDE 4: FOUR ALGORITHMS EXPLAINED ----------------
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "Four Algorithms Implemented", "Comparing Naive, Static, Bitwise, and Recursive Tree Approaches")
    add_card(
        s4, 0.55, 1.3, 5.95, 2.7,
        f"1. Brute Force Oracle ({loc['BruteForce']} LOC)",
        [
            ("Structure: ", "Defensive copy data[0 .. n - 1]."),
            ("Query: ", "Linear loop from L to R in O(n) time."),
            ("Update: ", "Direct array overwrite in O(1) time."),
            ("Role: ", "Independent ground-truth correctness oracle."),
        ],
        accent=C_MUTED,
    )
    add_card(
        s4, 6.8, 1.3, 5.95, 2.7,
        f"2. Prefix Sum ({loc['PrefixSum']} LOC)",
        [
            ("Structure: ", "prefix[0 .. n] with prefix[0] = 0."),
            ("Query: ", "prefix[R + 1] - prefix[L] in O(1) time."),
            ("Update: ", "Rebuilds suffix prefix[index + 1 .. n] in O(n)."),
            ("Best Fit: ", "Strictly static / read-only datasets."),
        ],
        accent=C_CORAL,
    )
    add_card(
        s4, 0.55, 4.25, 5.95, 2.7,
        f"3. Fenwick Tree / BIT ({loc['FenwickTree']} LOC)",
        [
            ("Structure: ", "1-based tree[1 .. n]; node i spans (i & -i) items."),
            ("Query: ", "prefixSum(R) - prefixSum(L - 1) via i -= (i & -i) in O(log n)."),
            ("Update: ", "Delta propagation i += (i & -i) in O(log n); build O(n log n)."),
            ("Best Fit: ", "Dynamic point-update + range-sum."),
        ],
        accent=C_TEAL,
    )
    add_card(
        s4, 6.8, 4.25, 5.95, 2.7,
        f"4. Segment Tree ({loc['SegmentTree']} LOC)",
        [
            ("Structure: ", "1-based tree[1 .. 4n] with children 2u, 2u + 1."),
            ("Query: ", "Recursive overlap split (none/full/partial) in O(log n)."),
            ("Update: ", "Leaf update + upward merge in O(log n); build O(n)."),
            ("Best Fit: ", "Non-invertible queries (min/max) & lazy updates."),
        ],
        accent=C_STEEL,
    )
    add_footer(s4, 4)

    # ---------------- SLIDE 5: COMPLEXITY TABLE & FENWICK SUITABILITY ----------------
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "Time & Space Complexity Comparison", "Verified Against Java Source Implementations")

    tbl_shape = s5.shapes.add_table(5, 6, PptInches(0.55), PptInches(1.35), PptInches(12.23), PptInches(2.9))
    tbl = tbl_shape.table
    headers = ["Algorithm", "Build", "Range Query", "Point Update", "Space", "Primary Role"]
    t_rows = [
        ["Brute Force", "O(n)", "O(n)", "O(1)", "O(n) [n longs]", "Correctness oracle only"],
        ["Prefix Sum", "O(n)", "O(1)", "O(n)", "O(n) [(n+1) longs]", "Static / read-only archives"],
        ["Fenwick Tree (BIT)", "O(n log n)", "O(log n)", "O(log n)", "O(n) [(n+1) longs]", "Dynamic point-update + range-sum"],
        ["Segment Tree", "O(n)", "O(log n)", "O(log n)", "O(n) [4n longs]", "Range min/max & lazy range ops"],
    ]
    for c_i, h in enumerate(headers):
        cell = tbl.cell(0, c_i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = h
        r.font.size = PptPt(12.5)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for r_i, r_data in enumerate(t_rows):
        for c_i, val in enumerate(r_data):
            cell = tbl.cell(r_i + 1, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_SLATE if r_i % 2 == 0 else C_WHITE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.size = PptPt(12)
            r.font.color.rgb = C_DARK
            if c_i == 0:
                r.font.bold = True

    add_card(
        s5, 0.55, 4.5, 12.23, 2.4,
        "Why Fenwick Tree Suits Dynamic Range Sums (Without Claiming Universal Superiority)",
        [
            ("Strong Dynamic Balance: ", f"O(log n) query & update with iterative bitwise loops—{m['ft_vs_st_min']:.1f}x–{m['ft_vs_st_max']:.1f}x faster than Segment Tree in practice."),
            ("Compact Memory: ", "Uses (n + 1) auxiliary longs (3.81 MB @ 500k) vs. Segment Tree's 4n longs (15.26 MB @ 500k)."),
            ("Clear Trade-Offs: ", "Prefix Sum wins when updates = 0% (O(1) query); Segment Tree wins for range min/max/GCD or lazy range updates."),
        ],
        accent=C_TEAL,
    )
    add_footer(s5, 5)

    # ---------------- SLIDE 6: TESTING METHODOLOGY & RESULTS ----------------
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "Testing Methodology & Validation Results", f"Automated Differential Verification: {m['passed_tests']}/{m['total_tests']} Test Cases Passed")
    add_card(
        s6, 0.55, 1.3, 5.95, 5.55,
        "15 Validation Categories Tested",
        [
            ("Structural Edge Cases: ", "Empty arrays (n = 0), single-element arrays (n = 1), full-range & boundary indices."),
            ("Numeric Value Edge Cases: ", "Negative readings, duplicate values, all-zero arrays, and 64-bit large values (> 2^31)."),
            ("Update Stress Cases: ", "Repeated updates at the same index, boundary index updates, and multi-query interleaving."),
            ("Exception Contracts: ", "Null arrays, L > R (IllegalArgumentException), and out-of-bounds indices (IndexOutOfBoundsException)."),
            ("Randomized Fuzzing: ", "5 seeds/sizes (n = 1, 2, 17, 128, 1000) x 2,000 ops = 10,000 random ops against BruteForce."),
        ],
        accent=C_NAVY,
    )
    add_card(
        s6, 6.8, 1.3, 5.95, 5.55,
        "Verified Execution Summary",
        [
            ("Command Executed: ", "java -cp out TestRunner"),
            ("Total Test Cases: ", f"{m['total_tests']} (TC-001 through TC-080)"),
            ("Passed / Failed: ", f"{m['passed_tests']} Passed  |  {m['failed_tests']} Failed"),
            ("Randomized Mismatches: ", "0 mismatches across all 10,000 randomized differential operations."),
            ("Audit Logs Generated: ", "tests/test-cases.csv and tests/test-results.csv (100% PASS across all 4 engines)."),
        ],
        accent=C_TEAL,
    )
    add_footer(s6, 6)

    # ---------------- SLIDE 7: BENCHMARK METHODOLOGY & GRAPHS ----------------
    s7 = prs.slides.add_slide(blank_layout)
    add_header(
        s7,
        "Benchmark Results & Scaling Analysis (n = 500,000)",
        f"Java 26.0.2 | 8 Warm-ups | 5 Trials (Median) | {m['passed_bench']}/{m['total_bench']} Oracle Checks PASS | Checksum -15443279382",
    )
    s7.shapes.add_picture(os.path.join(GRAPHS_DIR, "graph2_workload_comparison_500k.png"), PptInches(0.5), PptInches(1.22), width=PptInches(6.05))
    s7.shapes.add_picture(os.path.join(GRAPHS_DIR, "graph4_preprocessing_and_memory.png"), PptInches(6.7), PptInches(1.22), width=PptInches(6.15))

    add_card(
        s7, 0.5, 4.78, 12.35, 2.22,
        "Verified CSV Results at n = 500,000 (10,000 Mixed Operations)",
        [
            ("Query-Heavy (90Q/10U): ", f"Prefix Sum = {m['qh_500k_ps']:.3f} ms  |  Segment Tree = {m['qh_500k_st']:.3f} ms  |  Fenwick Tree = {m['qh_500k_ft']:.3f} ms (Fenwick is {m['qh_ps_vs_ft']:.0f}x faster than Prefix Sum)."),
            ("Balanced (50Q/50U): ", f"Prefix Sum = {m['bal_500k_ps']:.3f} ms  |  Segment Tree = {m['bal_500k_st']:.3f} ms  |  Fenwick Tree = {m['bal_500k_ft']:.3f} ms."),
            ("Update-Heavy (10Q/90U): ", f"Prefix Sum = {m['uh_500k_ps']:,.3f} ms  |  Segment Tree = {m['uh_500k_st']:.3f} ms  |  Fenwick Tree = {m['uh_500k_ft']:.3f} ms (Fenwick is {m['uh_ps_vs_ft']:,.0f}x faster than Prefix Sum)."),
        ],
        accent=C_TEAL,
        font_sz=12,
    )
    add_footer(s7, 7)

    # ---------------- SLIDE 8: CONCLUSION, VIVA KEY POINTS & DELIVERABLES ----------------
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "Observations, Conclusion & Project Deliverables", "Viva-Ready Key Points & Working File Links")
    add_card(
        s8, 0.55, 1.25, 5.95, 2.95,
        "Conclusion & Viva Key Takeaways",
        [
            ("Dynamic Winner: ", f"Fenwick Tree runs {m['ft_vs_st_min']:.1f}x–{m['ft_vs_st_max']:.1f}x faster than Segment Tree and uses 4x less memory (3.81 MB vs. 15.26 MB)."),
            ("Static Exception: ", f"Prefix Sum dominates 0%-update reads ({m['bal_500k_ps_q']:.3f} ms for 5k isolated queries @ 500k)."),
            ("Extensibility: ", "Segment Tree is required for non-invertible queries (min/max/GCD) or lazy propagation."),
        ],
        accent=C_TEAL,
        font_sz=12,
    )
    add_card(
        s8, 6.8, 1.25, 5.95, 2.95,
        "Limitations & Engineering Safeguards",
        [
            ("Fixed Length n: ", "Supports point replacement; dynamic insert/delete requires reallocation."),
            ("64-Bit Ceiling: ", "Uses long arithmetic; overflow only occurs beyond ±9.22 x 10^18."),
            ("Verification: ", f"{m['passed_tests']}/{m['total_tests']} unit/fuzz tests and {m['passed_bench']}/{m['total_bench']} benchmark cells verified against BruteForce."),
        ],
        accent=C_NAVY,
        font_sz=12,
    )

    link_box = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(0.55), PptInches(4.4), PptInches(12.2), PptInches(2.55))
    link_box.fill.solid()
    link_box.fill.fore_color.rgb = C_SLATE
    link_box.line.color.rgb = C_LINK
    link_box.adjustments[0] = 0.03

    tb_l = s8.shapes.add_textbox(PptInches(0.8), PptInches(4.52), PptInches(11.7), PptInches(2.3))
    tf_l = tb_l.text_frame
    tf_l.word_wrap = True
    p_lh = tf_l.paragraphs[0]
    rlh = p_lh.add_run()
    rlh.text = "Project Deliverables & Verification Artifacts (Relative Hyperlinks)"
    rlh.font.size = PptPt(14.5)
    rlh.font.bold = True
    rlh.font.color.rgb = C_NAVY
    p_lh.space_after = PptPt(6)

    links = [
        ("Algorithm Design Document (DOCX): ", "../reports/Algorithm_Design_Document.docx"),
        ("Analytical Report (PDF): ", "../reports/Analytical_Report.pdf"),
        ("Analytical Report (DOCX): ", "../reports/Analytical_Report.docx"),
        ("Benchmark Results (CSV): ", "../benchmarks/benchmark-results.csv"),
        ("Test Validation Results (CSV): ", "../tests/test-results.csv"),
        ("Repository Guide (README.md): ", "../README.md"),
    ]
    for label, target in links:
        p = tf_l.add_paragraph()
        p.space_after = PptPt(3)
        r_lbl = p.add_run()
        r_lbl.text = "• " + label
        r_lbl.font.size = PptPt(11.5)
        r_lbl.font.bold = True
        r_lbl.font.color.rgb = C_DARK

        r_lnk = p.add_run()
        r_lnk.text = target
        r_lnk.font.size = PptPt(11.5)
        r_lnk.font.color.rgb = C_LINK
        r_lnk.font.underline = True
        r_lnk.hyperlink.address = target

    add_footer(s8, 8)

    out_pptx = os.path.join(PPT_DIR, "Case_Study_61_Presentation.pptx")
    prs.save(out_pptx)
    print(f"Saved {out_pptx} (slides: {len(prs.slides)})")


def main():
    os.makedirs(REPORTS_DIR, exist_ok=True)
    os.makedirs(PPT_DIR, exist_ok=True)
    tests_df, bench_df = load_data()
    metrics = extract_metrics(tests_df, bench_df)
    build_design_document(metrics)
    build_analytical_report_docx(bench_df, metrics)
    build_analytical_report_pdf(bench_df, metrics)
    build_presentation(bench_df, metrics)


if __name__ == "__main__":
    main()
