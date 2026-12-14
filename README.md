# Case Study 61: Range Sum Query Engine

A terminal-based Java implementation and empirical study comparing **Brute Force**, **Prefix Sum**, **Fenwick Tree (Binary Indexed Tree)**, and **Segment Tree** for dynamic range-sum queries and point updates.

---

## Student & Course Details

| Field | Details |
| :--- | :--- |
| **Student Name** | Om Maurya |
| **Roll Number** | 150096725208 |
| **University** | ITM Skills University |
| **Course** | B.Tech Computer Science and Engineering |
| **Batch** | 2025–2029 |
| **Semester** | III |
| **Subject** | Data Structures and Algorithms II (DSA II) |
| **Cohort** | Jeff Bezos |
| **Project** | Case Study 61 – Range Sum Query Engine |
| **Topic** | Segment Trees and Fenwick Trees |

---

## 1. Project Description

A utility-meter analysis system ingests a chronological sequence of daily numerical consumption readings $A[0 \dots n-1]$ and must evaluate arbitrary contiguous interval sums `RANGE_SUM(L, R)` while individual readings are revised via `POINT_UPDATE(index, newValue)`.

This repository provides a reproducible algorithmic comparison across four engines sharing a unified 0-based inclusive Java interface (`RangeSumEngine`):

1. **Brute Force (`BruteForce.java`):** Direct flat-array scan used as the independent correctness oracle.
2. **Prefix Sum (`PrefixSum.java`):** Static cumulative-sum baseline with $O(1)$ range queries and $O(n)$ suffix rebuilds on point updates.
3. **Fenwick Tree / Binary Indexed Tree (`FenwickTree.java`):** Dynamic logarithmic tree mapping 0-based indices to 1-based `i = index + 1` and using low-bit isolation `i & -i`.
4. **Segment Tree (`SegmentTree.java`):** Recursive 1-indexed binary interval tree of size `4n` supporting $O(n)$ construction and $O(\log n)$ queries and updates.

---

## 2. Features

- **Unified 0-Based Inclusive API:** `rangeSum(left, right)` and `pointUpdate(index, newValue)` across all four implementations.
- **64-Bit Overflow Protection:** Uses signed 64-bit `long` accumulators for sums and supports positive, zero, and negative readings.
- **Defensive Validation:** Rejects `null` constructors, empty-dataset operations, and inverted ranges (`left > right`) with `IllegalArgumentException`, and out-of-bounds indices with `IndexOutOfBoundsException`.
- **Interactive Terminal CLI (`Main.java`):** Switch engines, load custom readings, run queries/updates with nanosecond timing, compare all four engines side by side, or run the official worked example.
- **Automated Differential Test Suite (`TestRunner.java`):** 80 test cases across 15 edge-case categories plus 10,000 randomized operations verified against `BruteForce`.
- **Reproducible Benchmark Harness (`BenchmarkRunner.java`):** Measures preprocessing, isolated query/update batches, and mixed workloads (90/10, 50/50, 10/90) across $n = 1,000$ to $500,000$.

---

## 3. Technologies Used

- **Java (JDK 26.0.2; standard libraries only, compatible with JDK 17+)**
- **CSV Experiment Logs:** `tests/test-cases.csv`, `tests/test-results.csv`, `benchmarks/benchmark-results.csv`
- **Python 3 (optional, for regenerating graphs and reports):** `pandas`, `numpy`, `matplotlib`, `python-docx`, `reportlab`, `python-pptx`

---

## 4. Project Structure

```text
RangeSumQueryEngine/
├── src/
│   ├── RangeSumEngine.java          # Common 0-based interface
│   ├── BruteForce.java              # O(n) query / O(1) update correctness oracle
│   ├── PrefixSum.java               # O(n) build / O(1) query / O(n) update
│   ├── FenwickTree.java             # O(n log n) build / O(log n) query & update
│   ├── SegmentTree.java             # O(n) build / O(log n) query & update
│   ├── TestRunner.java              # 80-test validation suite -> tests/*.csv
│   ├── BenchmarkRunner.java         # Reproducible benchmark harness -> benchmarks/*.csv
│   └── Main.java                    # Interactive CLI + Worked Example runner
├── tests/
│   ├── test-cases.csv               # Test definitions (80 cases)
│   └── test-results.csv             # Actual PASS/FAIL validation log
├── benchmarks/
│   ├── benchmark-results.csv        # Measured median runtimes & memory (54 configs)
│   ├── benchmark-methodology.md     # Experimental controls & timing protocol
│   └── graphs/                      # 5 labelled PNG charts generated from CSV
├── reports/
│   ├── Algorithm_Design_Document.docx
│   ├── Analytical_Report.docx
│   └── Analytical_Report.pdf        # 6-page report with title page, tables & graphs
├── presentation/
│   └── Case_Study_61_Presentation.pptx  # 8-slide viva deck with hyperlinks
├── scripts/
│   ├── generate_graphs.py           # Generates PNG graphs from benchmark CSV
│   └── generate_docs.py             # Generates DOCX, PDF, and PPTX deliverables
├── .gitignore
├── FINAL_AUDIT_REPORT.md
└── README.md
```

---

## 5. Complexity Comparison

| Algorithm | Build | Range Query | Point Update | Space | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Brute Force** | $O(n)$ | $O(n)$ | $O(1)$ | $O(n)$ | Correctness oracle (`n` longs) |
| **Prefix Sum** | $O(n)$ | $O(1)$ | $O(n)$ | $O(n)$ | Best for strictly static data (`n + 1` longs) |
| **Fenwick Tree** | $O(n \log n)$ | $O(\log n)$ | $O(\log n)$ | $O(n)$ | Strongest dynamic range-sum balance (`n + 1` longs) |
| **Segment Tree** | $O(n)$ | $O(\log n)$ | $O(\log n)$ | $O(n)$ | Best for range min/max/GCD & lazy updates (`4n` longs) |

**Why Fenwick Tree suits dynamic range-sum queries:** It balances $O(\log n)$ queries and updates with a compact `n + 1` array and iterative bitwise arithmetic (`i & -i`), avoiding recursive call overhead and $4n$ memory. It is not universally best—Prefix Sum is faster for strictly read-only workloads ($O(1)$ queries), and Segment Tree is required when non-invertible operations (such as range minimum/maximum) or lazy range updates are needed.

---

## 6. Prerequisites

1. **Java Development Kit (JDK 17+ recommended; verified on JDK 26.0.2):**
   ```bash
   javac -version
   java -version
   ```
   *macOS Note:* If `javac` is not on your default `PATH`, export `JAVA_HOME`:
   ```bash
   export JAVA_HOME=/Library/Java/JavaVirtualMachines/jdk-26.jdk/Contents/Home
   export PATH="$JAVA_HOME/bin:$PATH"
   ```
2. **Python 3 (optional, only needed to regenerate graphs/documents):**
   ```bash
   python3 -m pip install pandas numpy matplotlib python-docx reportlab python-pptx
   ```

---

## 7. Compilation, Execution, Testing & Benchmarking

Run all commands from the `RangeSumQueryEngine/` root directory:

### Compile All Java Sources
```bash
mkdir -p out
javac -d out src/*.java
```

### Run the Interactive CLI
```bash
java -cp out Main
```

### Run the Worked Example Directly
```bash
java -cp out Main --worked-example
```
**Sample Output:**
```text
=== SECTION 7 WORKED EXAMPLE ===
Initial Array: [10, 20, 30, 40, 50]

Algorithm: Brute Force (Oracle)
  Op 1: RANGE_SUM(1, 3)      -> 90 (expected: 90)
  Op 2: POINT_UPDATE(2, 35)  -> Array: [10, 20, 35, 40, 50]
  Op 3: RANGE_SUM(1, 3)      -> 95 (expected: 95)
  Op 4: RANGE_SUM(0, 4)      -> 155 (expected: 155)
... (identical results across Prefix Sum, Fenwick Tree, and Segment Tree)
```

### Run the Validation Test Suite
```bash
java -cp out TestRunner
```
**Sample Output:**
```text
Total Test Cases: 80 | Passed: 80 | Failed: 0
CSV logs written to tests/test-cases.csv and tests/test-results.csv
```

### Run the Benchmark Harness
```bash
java -cp out BenchmarkRunner
```
Runs 8 JVM warm-up rounds, verifies every `(n, workload)` sequence against `BruteForce`, executes 5 timed trials per configuration across $n \in \{1000, 5000, 10000, 50000, 100000, 500000\}$, and saves median runtimes to `benchmarks/benchmark-results.csv`.

### Regenerate Graphs & Reports (Optional)
```bash
python3 scripts/generate_graphs.py
python3 scripts/generate_docs.py
```

---

## 8. Testing & Benchmark Summary

- **Testing:** `80/80` validation tests passed (`0` failures), including empty arrays, single-element arrays, negative values, duplicates, zeros, 64-bit integers, invalid indices/ranges, repeated updates, and `10,000` randomized differential operations against `BruteForce`.
- **Benchmark Verification (`54/54` oracle checks PASS, anti-DCE checksum `-15443279382`):**
  - At $n = 500,000$ (Balanced, isolated batches), Prefix Sum executes 5,000 queries in `0.032 ms` (vs. Fenwick `0.134 ms`, Segment `0.939 ms`), but 5,000 updates take `675.674 ms`.
  - At $n = 500,000$ **Query-Heavy (90Q/10U)** mixed workload (10,000 ops): Prefix Sum takes `134.744 ms`, Segment Tree takes `1.711 ms`, and Fenwick Tree takes `0.286 ms` (**472x faster** than Prefix Sum).
  - At $n = 500,000$ **Update-Heavy (10Q/90U)** mixed workload (10,000 ops): Prefix Sum takes `1,228.689 ms`, Segment Tree takes `1.135 ms`, and Fenwick Tree takes `0.368 ms` (**3,335x faster** than Prefix Sum).
  - Across all 18 `(n, workload)` configurations, Fenwick Tree runs **3.1x–6.0x faster** than Segment Tree and uses **4x less auxiliary memory** (`3.81 MB` vs. `15.26 MB` at $n = 500,000$).
