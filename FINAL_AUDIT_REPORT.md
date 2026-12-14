# FINAL AUDIT REPORT — CASE STUDY 61: RANGE SUM QUERY ENGINE

- **Student Name:** Om Maurya
- **Roll Number:** 150096725208
- **University:** ITM Skills University
- **Course:** B.Tech Computer Science and Engineering (Batch 2025–2029, Semester III)
- **Subject:** Data Structures and Algorithms II (DSA II)
- **Cohort:** Jeff Bezos
- **Project:** Case Study 61 – Range Sum Query Engine (Segment Trees and Fenwick Trees)
- **Audit Date:** 2026-12-14
- **JDK Verified:** Java `26.0.2` (`javac 26.0.2`, Mac OS X `aarch64`)

---

## 1. Summary of Issues Found & Corrections Applied

1. **Stray Unrelated Text in Java Source Files:**
   - `src/BenchmarkRunner.java` (lines 417–610) contained 194 lines of commented Hinglish viva notes, external image URLs, and pseudocode fragments appended after the closing brace. **Removed cleanly.**
   - `src/TestRunner.java` (lines 611–874) contained 264 lines of commented Hinglish DSA-II syllabus revision notes appended after the closing brace. **Removed cleanly.**
   - `src/Main.java` (line 102) displayed `O(1) build` for Brute Force even though `BruteForce` performs an `O(n)` array copy. **Corrected to `O(n) build`.**
2. **Missing / Incomplete Student Details:**
   - Confirmed student details (`Om Maurya`, Roll Number `150096725208`, `ITM Skills University`, `B.Tech Computer Science and Engineering`, `Batch 2025–2029`, `Semester III`, `Data Structures and Algorithms II (DSA II)`, `Cohort: Jeff Bezos`) were missing from `README.md`, `reports/*`, and `presentation/Case_Study_61_Presentation.pptx`. **Added consistently across all deliverables.**
3. **Stale Benchmark Figures & Graphs Out of Sync with CSV:**
   - `benchmarks/benchmark-results.csv` (54 configurations) contained verified values (e.g., at $n = 500,000$ Query-Heavy: Prefix Sum `134.744 ms`, Segment Tree `1.711 ms`, Fenwick Tree `0.286 ms`), whereas older reports, PPTX slides, `README.md`, and PNG graphs reflected earlier figures (`146.71 ms`, `1.81 ms`, `0.36 ms`, `0.031 ms`, etc.) and an outdated anomaly note (`0.497 ms vs 0.193 ms`).
   - **Regenerated all 5 PNG graphs** via `scripts/generate_graphs.py` directly from `benchmarks/benchmark-results.csv`.
   - **Refactored `scripts/generate_docs.py`** to compute all reported metrics, speedups, and LOC dynamically from `benchmarks/benchmark-results.csv`, `tests/test-results.csv`, and `src/*.java`, then regenerated `Algorithm_Design_Document.docx`, `Analytical_Report.docx`, `Analytical_Report.pdf` (6 pages with Title Page), and `Case_Study_61_Presentation.pptx` (8 slides with verified figures and hyperlinks).
   - **Updated `README.md` and `benchmarks/benchmark-methodology.md`** to match the verified CSV and environment.
4. **Generated Clutter & `.gitignore`:**
   - Added `*.zip` to `.gitignore` and removed `.DS_Store`, `out/`, `*.class`, and `__pycache__/` prior to packaging the final submission ZIP.

---

## 2. Verification Results

- **Compilation:** `javac -Xlint:all -d out src/*.java` exited with code `0` and `0` warnings.
- **Worked Example (`Main --worked-example`):** Passed identically across `BruteForce`, `PrefixSum`, `FenwickTree`, and `SegmentTree` (`90`, `[10, 20, 35, 40, 50]`, `95`, `155`).
- **Interactive CLI (`Main`):** Verified menu interaction, algorithm selection, query/update execution, and clean exit.
- **Test Suite (`TestRunner`):** `Total Test Cases: 80 | Passed: 80 | Failed: 0`, covering empty arrays, single-element arrays, negative values, duplicates, zeros, 64-bit large values, repeated/boundary updates, invalid indices/ranges, null inputs, and 10,000 randomized differential operations against `BruteForce`.
- **Benchmark Harness (`BenchmarkRunner`):** Executed in isolated verification workspace (`54/54` oracle checks `PASS`, deterministic anti-DCE checksum `-15443279382`, ~32 s).
- **Documents & Presentation:** Verified `Analytical_Report.pdf` (6 pages, all 5 graphs embedded, clean visual rendering), `Analytical_Report.docx`, `Algorithm_Design_Document.docx`, and `Case_Study_61_Presentation.pptx` (8 slides, `testzip() == None`, `0` out-of-bounds shapes, all 6 relative hyperlinks resolve).
- **Security & GitHub Readiness:** Scanned all files for secrets, tokens, passwords, and stray notes; none remain.

---

## 3. Readiness Assessment

- **Academic Submission Ready:** **Yes**
- **GitHub Upload Ready:** **Yes**
