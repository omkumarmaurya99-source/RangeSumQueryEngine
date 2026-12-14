import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.util.Arrays;
import java.util.Locale;
import java.util.Random;

/**
 * Reproducible benchmarking harness for Case Study 61: Range Sum Query Engine.
 *
 * <p>Evaluates {@link PrefixSum}, {@link FenwickTree}, and {@link SegmentTree} across:
 * <ul>
 *   <li>Dataset sizes: 1,000; 5,000; 10,000; 50,000; 100,000; 500,000</li>
 *   <li>Workloads: Query-heavy (90% Q / 10% U), Balanced (50% Q / 50% U),
 *       and Update-heavy (10% Q / 90% U)</li>
 * </ul>
 *
 * <p>Methodology highlights:
 * <ol>
 *   <li>Deterministic datasets and operation sequences generated from fixed seeds.</li>
 *   <li>Correctness verified against {@link BruteForce} before timed runs.</li>
 *   <li>JVM warm-up executed prior to measurement to stabilize JIT compilation.</li>
 *   <li>Preprocessing, batched query execution, batched update execution, and
 *       interleaved mixed-workload execution timed separately via {@code System.nanoTime()}.</li>
 *   <li>Each configuration repeated {@code TRIALS = 5} times and summarized by median.</li>
 * </ol>
 */
public class BenchmarkRunner {

    private static final int[] DATASET_SIZES = {1_000, 5_000, 10_000, 50_000, 100_000, 500_000};
    private static final int OPERATIONS_PER_WORKLOAD = 10_000;
    private static final int TRIALS = 5;
    private static final int WARMUP_ROUNDS = 8;
    private static final long DATASET_SEED = 61001L;
    private static final long WORKLOAD_SEED_BASE = 610000L;

    // Prevent JIT dead-code elimination across timed loops
    private static volatile long blackholeSink = 0L;

    private enum WorkloadType {
        QUERY_HEAVY("Query-Heavy (90Q/10U)", 90),
        BALANCED("Balanced (50Q/50U)", 50),
        UPDATE_HEAVY("Update-Heavy (10Q/90U)", 10);

        final String label;
        final int queryPercent;

        WorkloadType(String label, int queryPercent) {
            this.label = label;
            this.queryPercent = queryPercent;
        }
    }

    private static final class WorkloadData {
        final long[] initialReadings;
        final boolean[] isQuery;
        final int[] arg1; // left index (query) or target index (update)
        final long[] arg2; // right index (query) or newValue (update)
        final int queryCount;
        final int updateCount;

        // Pre-extracted arrays for isolated batched query & update timing
        final int[] queryLefts;
        final int[] queryRights;
        final int[] updateIndices;
        final long[] updateValues;

        WorkloadData(int n, WorkloadType type, long seed) {
            Random dataRng = new Random(DATASET_SEED + n);
            this.initialReadings = new long[n];
            for (int i = 0; i < n; i++) {
                initialReadings[i] = dataRng.nextInt(100_001) - 20_000; // [-20000, 80000]
            }

            Random opRng = new Random(seed);
            int totalOps = OPERATIONS_PER_WORKLOAD;
            int qTarget = (totalOps * type.queryPercent) / 100;
            int uTarget = totalOps - qTarget;

            // Construct exact ratio then Fisher-Yates shuffle
            this.isQuery = new boolean[totalOps];
            for (int i = 0; i < qTarget; i++) {
                isQuery[i] = true;
            }
            for (int i = totalOps - 1; i > 0; i--) {
                int j = opRng.nextInt(i + 1);
                boolean tmp = isQuery[i];
                isQuery[i] = isQuery[j];
                isQuery[j] = tmp;
            }

            this.arg1 = new int[totalOps];
            this.arg2 = new long[totalOps];
            this.queryLefts = new int[qTarget];
            this.queryRights = new int[qTarget];
            this.updateIndices = new int[uTarget];
            this.updateValues = new long[uTarget];
            this.queryCount = qTarget;
            this.updateCount = uTarget;

            int qi = 0;
            int ui = 0;
            for (int i = 0; i < totalOps; i++) {
                if (isQuery[i]) {
                    int a = opRng.nextInt(n);
                    int b = opRng.nextInt(n);
                    int l = Math.min(a, b);
                    int r = Math.max(a, b);
                    arg1[i] = l;
                    arg2[i] = r;
                    queryLefts[qi] = l;
                    queryRights[qi] = r;
                    qi++;
                } else {
                    int idx = opRng.nextInt(n);
                    long val = opRng.nextInt(100_001) - 20_000;
                    arg1[i] = idx;
                    arg2[i] = val;
                    updateIndices[ui] = idx;
                    updateValues[ui] = val;
                    ui++;
                }
            }
        }
    }

    public static void main(String[] args) {
        String baseDir = resolveBaseDir();
        File benchmarksDir = new File(baseDir, "benchmarks");
        if (!benchmarksDir.exists()) {
            benchmarksDir.mkdirs();
        }
        File csvFile = new File(benchmarksDir, "benchmark-results.csv");

        System.out.println("==================================================================");
        System.out.println("  CASE STUDY 61 - REPRODUCIBLE EXPERIMENTAL BENCHMARKING");
        System.out.println("==================================================================");
        System.out.println("Java Version : " + System.getProperty("java.version"));
        System.out.println("OS / Arch    : " + System.getProperty("os.name") + " / " + System.getProperty("os.arch"));
        System.out.println("Ops / Run    : " + OPERATIONS_PER_WORKLOAD);
        System.out.println("Trials / Cfg : " + TRIALS + " (median reported)");
        System.out.println("Warmup Rounds: " + WARMUP_ROUNDS);
        System.out.println("------------------------------------------------------------------");

        runWarmup();

        try (PrintWriter out = new PrintWriter(new BufferedWriter(new FileWriter(csvFile)))) {
            out.println("Dataset_Size,Workload,Total_Operations,Query_Count,Update_Count,"
                    + "Algorithm,Preprocessing_Time_ms,Query_Time_ms,Update_Time_ms,"
                    + "Mixed_Workload_Time_ms,Total_Time_ms,Aux_Structure_Bytes,"
                    + "Total_Engine_Memory_Bytes,Correctness_Check");

            for (int n : DATASET_SIZES) {
                for (WorkloadType wt : WorkloadType.values()) {
                    long seed = WORKLOAD_SEED_BASE + n * 31L + wt.ordinal();
                    WorkloadData workload = new WorkloadData(n, wt, seed);

                    boolean verified = verifyCorrectnessAgainstOracle(workload);
                    String status = verified ? "PASS" : "FAIL";
                    if (!verified) {
                        System.err.printf("ERROR: Correctness check failed for n=%d, workload=%s%n",
                                n, wt.label);
                        System.exit(1);
                    }

                    for (int algoId = 1; algoId <= 3; algoId++) {
                        BenchmarkStats stats = measureAlgorithm(algoId, workload);
                        out.printf(Locale.US,
                                "%d,%s,%d,%d,%d,%s,%.6f,%.6f,%.6f,%.6f,%.6f,%d,%d,%s%n",
                                n,
                                csv(wt.label),
                                OPERATIONS_PER_WORKLOAD,
                                workload.queryCount,
                                workload.updateCount,
                                csv(stats.algorithmName),
                                stats.medianBuildMs,
                                stats.medianQueryMs,
                                stats.medianUpdateMs,
                                stats.medianMixedMs,
                                stats.medianBuildMs + stats.medianMixedMs,
                                stats.auxStructureBytes,
                                stats.totalMemoryBytes,
                                status);

                        System.out.printf(Locale.US,
                                "n=%-6d | %-22s | %-12s | Build=%7.3f ms | Q=%7.3f ms | U=%8.3f ms | Mixed=%8.3f ms | %s%n",
                                n,
                                wt.label,
                                stats.algorithmName,
                                stats.medianBuildMs,
                                stats.medianQueryMs,
                                stats.medianUpdateMs,
                                stats.medianMixedMs,
                                status);
                    }
                }
            }
        } catch (IOException e) {
            throw new RuntimeException("Failed to write benchmark CSV: " + e.getMessage(), e);
        }

        System.out.println("------------------------------------------------------------------");
        System.out.println("Benchmark complete. Results saved to: " + csvFile.getPath());
        System.out.println("Blackhole checksum (anti-DCE): " + blackholeSink);
    }

    private static void runWarmup() {
        System.out.println("Executing JVM warm-up rounds...");
        WorkloadData warmupData = new WorkloadData(10_000, WorkloadType.BALANCED, 999L);
        for (int round = 0; round < WARMUP_ROUNDS; round++) {
            for (int algoId = 1; algoId <= 3; algoId++) {
                RangeSumEngine engine = instantiate(algoId, warmupData.initialReadings);
                long acc = executeMixed(engine, warmupData);
                blackholeSink ^= acc;
            }
        }
        System.out.println("Warm-up finished.\n");
    }

    /**
     * Verifies every query result and final array state of PrefixSum, FenwickTree,
     * and SegmentTree against the BruteForce oracle on the exact workload sequence.
     */
    private static boolean verifyCorrectnessAgainstOracle(WorkloadData w) {
        BruteForce oracle = new BruteForce(w.initialReadings);
        PrefixSum ps = new PrefixSum(w.initialReadings);
        FenwickTree ft = new FenwickTree(w.initialReadings);
        SegmentTree st = new SegmentTree(w.initialReadings);

        for (int i = 0; i < OPERATIONS_PER_WORKLOAD; i++) {
            if (w.isQuery[i]) {
                int l = w.arg1[i];
                int r = (int) w.arg2[i];
                long expected = oracle.rangeSum(l, r);
                if (ps.rangeSum(l, r) != expected
                        || ft.rangeSum(l, r) != expected
                        || st.rangeSum(l, r) != expected) {
                    return false;
                }
            } else {
                int idx = w.arg1[i];
                long val = w.arg2[i];
                oracle.pointUpdate(idx, val);
                ps.pointUpdate(idx, val);
                ft.pointUpdate(idx, val);
                st.pointUpdate(idx, val);
            }
        }

        long[] expectedFinal = oracle.toArray();
        return Arrays.equals(expectedFinal, ps.toArray())
                && Arrays.equals(expectedFinal, ft.toArray())
                && Arrays.equals(expectedFinal, st.toArray());
    }

    private static final class BenchmarkStats {
        final String algorithmName;
        final double medianBuildMs;
        final double medianQueryMs;
        final double medianUpdateMs;
        final double medianMixedMs;
        final long auxStructureBytes;
        final long totalMemoryBytes;

        BenchmarkStats(
                String algorithmName,
                double medianBuildMs,
                double medianQueryMs,
                double medianUpdateMs,
                double medianMixedMs,
                long auxStructureBytes,
                long totalMemoryBytes) {
            this.algorithmName = algorithmName;
            this.medianBuildMs = medianBuildMs;
            this.medianQueryMs = medianQueryMs;
            this.medianUpdateMs = medianUpdateMs;
            this.medianMixedMs = medianMixedMs;
            this.auxStructureBytes = auxStructureBytes;
            this.totalMemoryBytes = totalMemoryBytes;
        }
    }

    private static BenchmarkStats measureAlgorithm(int algoId, WorkloadData w) {
        double[] buildTimes = new double[TRIALS];
        double[] queryTimes = new double[TRIALS];
        double[] updateTimes = new double[TRIALS];
        double[] mixedTimes = new double[TRIALS];

        String algoName = "";
        long totalMemBytes = 0L;
        long auxStructBytes = 0L;

        for (int t = 0; t < TRIALS; t++) {
            // 1. Measure preprocessing + mixed workload
            long b0 = System.nanoTime();
            RangeSumEngine mixedEngine = instantiate(algoId, w.initialReadings);
            long b1 = System.nanoTime();
            buildTimes[t] = (b1 - b0) / 1_000_000.0;

            algoName = mixedEngine.getAlgorithmName();
            totalMemBytes = mixedEngine.getAuxiliaryMemoryBytes();
            auxStructBytes = computeStructureOnlyBytes(algoId, w.initialReadings.length);

            long m0 = System.nanoTime();
            long mixedAcc = executeMixed(mixedEngine, w);
            long m1 = System.nanoTime();
            mixedTimes[t] = (m1 - m0) / 1_000_000.0;
            blackholeSink ^= mixedAcc;

            // 2. Measure isolated batched query execution on fresh instance
            RangeSumEngine queryEngine = instantiate(algoId, w.initialReadings);
            long q0 = System.nanoTime();
            long qAcc = executeQueriesOnly(queryEngine, w.queryLefts, w.queryRights);
            long q1 = System.nanoTime();
            queryTimes[t] = (q1 - q0) / 1_000_000.0;
            blackholeSink ^= qAcc;

            // 3. Measure isolated batched update execution on fresh instance
            RangeSumEngine updateEngine = instantiate(algoId, w.initialReadings);
            long u0 = System.nanoTime();
            executeUpdatesOnly(updateEngine, w.updateIndices, w.updateValues);
            long u1 = System.nanoTime();
            updateTimes[t] = (u1 - u0) / 1_000_000.0;
            blackholeSink ^= updateEngine.get(w.updateIndices[w.updateIndices.length - 1]);
        }

        return new BenchmarkStats(
                algoName,
                median(buildTimes),
                median(queryTimes),
                median(updateTimes),
                median(mixedTimes),
                auxStructBytes,
                totalMemBytes);
    }

    private static long executeMixed(RangeSumEngine engine, WorkloadData w) {
        long acc = 0L;
        int len = w.isQuery.length;
        for (int i = 0; i < len; i++) {
            if (w.isQuery[i]) {
                acc ^= engine.rangeSum(w.arg1[i], (int) w.arg2[i]);
            } else {
                engine.pointUpdate(w.arg1[i], w.arg2[i]);
            }
        }
        return acc;
    }

    private static long executeQueriesOnly(RangeSumEngine engine, int[] lefts, int[] rights) {
        long acc = 0L;
        for (int i = 0; i < lefts.length; i++) {
            acc ^= engine.rangeSum(lefts[i], rights[i]);
        }
        return acc;
    }

    private static void executeUpdatesOnly(RangeSumEngine engine, int[] indices, long[] values) {
        for (int i = 0; i < indices.length; i++) {
            engine.pointUpdate(indices[i], values[i]);
        }
    }

    private static RangeSumEngine instantiate(int algoId, long[] initial) {
        switch (algoId) {
            case 1:
                return new PrefixSum(initial);
            case 2:
                return new FenwickTree(initial);
            case 3:
                return new SegmentTree(initial);
            default:
                throw new IllegalArgumentException("Unknown algoId: " + algoId);
        }
    }

    private static long computeStructureOnlyBytes(int algoId, int n) {
        switch (algoId) {
            case 1: // prefix[n + 1]
            case 2: // tree[n + 1]
                return (long) (n + 1) * Long.BYTES;
            case 3: // tree[4 * n]
                return (long) (4 * n) * Long.BYTES;
            default:
                return 0L;
        }
    }

    private static double median(double[] values) {
        double[] copy = Arrays.copyOf(values, values.length);
        Arrays.sort(copy);
        int mid = copy.length / 2;
        if (copy.length % 2 == 1) {
            return copy[mid];
        }
        return (copy[mid - 1] + copy[mid]) / 2.0;
    }

    private static String resolveBaseDir() {
        File dir = new File("benchmarks");
        if (dir.exists() && dir.isDirectory()) {
            return ".";
        }
        File nested = new File("RangeSumQueryEngine/benchmarks");
        if (nested.exists() && nested.isDirectory()) {
            return "RangeSumQueryEngine";
        }
        return ".";
    }

    private static String csv(String s) {
        return "\"" + s.replace("\"", "\"\"") + "\"";
    }
}
