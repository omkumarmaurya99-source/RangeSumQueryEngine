# Benchmark Methodology – Case Study 61: Range Sum Query Engine

## 1. Objective
Evaluate the practical runtime and memory scaling of three range-sum algorithms—**Prefix Sum**, **Fenwick Tree (Binary Indexed Tree)**, and **Segment Tree**—across varying dataset sizes and query/update ratios.

## 2. Benchmark Environment
- **Language & Runtime:** Java `26.0.2` (OpenJDK / HotSpot 64-Bit Server VM; standard libraries only)
- **Operating System / Architecture:** Mac OS X (`aarch64`)
- **Timing API:** `System.nanoTime()` converted to milliseconds (`ms`)

## 3. Experimental Matrix
- **Dataset Sizes ($n$):** `1,000`, `5,000`, `10,000`, `50,000`, `100,000`, `500,000`
- **Operations per Workload ($M$):** `10,000` operations per run (held constant across $n$ so scaling depends solely on data structure complexity relative to $n$)
- **Workloads Investigated:**
  1. **Query-Heavy:** 90% `RANGE_SUM` ($9,000$ queries), 10% `POINT_UPDATE` ($1,000$ updates)
  2. **Balanced:** 50% `RANGE_SUM` ($5,000$ queries), 50% `POINT_UPDATE` ($5,000$ updates)
  3. **Update-Heavy:** 10% `RANGE_SUM` ($1,000$ queries), 90% `POINT_UPDATE` ($9,000$ updates)

## 4. Dataset & Workload Determinism
- Initial readings are generated deterministically using `java.util.Random(DATASET_SEED + n)` (`DATASET_SEED = 61001L`) with values in `[-20,000, 80,000]`.
- Operation sequences are generated deterministically using `java.util.Random(WORKLOAD_SEED_BASE + n * 31L + workloadOrdinal)` (`WORKLOAD_SEED_BASE = 610000L`) with exact query/update counts shuffled via Fisher–Yates.
- All three algorithms receive identical initial arrays and identical operation sequences for every `(n, workload)` pair.

## 5. Timing & Anti-Distortion Controls
1. **Oracle Verification Before Timing:** Each `(n, workload)` sequence is executed in full against `BruteForce` before timing begins; every query output and final array state must match `100%` (`PASS`).
2. **JVM Warm-Up:** `8` full rounds across all three algorithms at $n = 10,000$ run before timed measurements to trigger HotSpot C1/C2 JIT compilation.
3. **Separation of Phases:**
   - *Preprocessing Time:* Constructor execution time (`new PrefixSum`, `new FenwickTree`, `new SegmentTree`).
   - *Mixed Workload Time:* Total time to execute the interleaved $10,000$-operation sequence without per-operation `System.nanoTime()` calls (avoiding timer overhead distorting $O(1)$ Prefix Sum queries).
   - *Query Time & Update Time:* Measured in isolated batched loops over the exact extracted query and update operations from the workload on fresh engine instances.
   - *Total Time:* `Preprocessing_Time_ms + Mixed_Workload_Time_ms`.
4. **Anti-DCE (Dead-Code Elimination) Checksum:** Query outputs are XOR-accumulated into a `volatile long blackholeSink` printed at program exit (deterministic checksum: `-15443279382`).
5. **No Timed I/O:** No file I/O or console printing occurs inside any timed region.
6. **Repeated Trials & Median Aggregation:** Each configuration is measured over `TRIALS = 5` independent runs and summarized by the **median** runtime in milliseconds (`ms`) to reduce OS scheduling and GC jitter.

## 6. Memory Measurement
- `Aux_Structure_Bytes` records exact deterministic auxiliary tree/prefix array storage:
  - Prefix Sum: $(n + 1) \times 8$ bytes
  - Fenwick Tree: $(n + 1) \times 8$ bytes
  - Segment Tree: $4n \times 8$ bytes
- `Total_Engine_Memory_Bytes` additionally includes the $n \times 8$ bytes backing `data[]` array maintained by each engine for `get()` / `toArray()` consistency.
