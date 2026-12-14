import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/**
 * Correctness validation suite for Range Sum Query Engine (Case Study 61).
 *
 * <p>Uses {@link BruteForce} as the independent correctness oracle and verifies
 * {@link PrefixSum}, {@link FenwickTree}, and {@link SegmentTree} across all
 * 15 required test categories, including edge cases, exception handling,
 * worked example verification, and randomized differential fuzzing.
 *
 * <p>Outputs structured CSV logs to {@code tests/test-cases.csv} and
 * {@code tests/test-results.csv}.
 */
public class TestRunner {

    private static final long FIXED_SEED = 2026061L;

    private static final class TestRecord {
        final String testId;
        final String category;
        final String inputDesc;
        final String operationDesc;
        final String expected;
        final String prefixActual;
        final String fenwickActual;
        final String segmentActual;
        final boolean passed;

        TestRecord(
                String testId,
                String category,
                String inputDesc,
                String operationDesc,
                String expected,
                String prefixActual,
                String fenwickActual,
                String segmentActual,
                boolean passed) {
            this.testId = testId;
            this.category = category;
            this.inputDesc = inputDesc;
            this.operationDesc = operationDesc;
            this.expected = expected;
            this.prefixActual = prefixActual;
            this.fenwickActual = fenwickActual;
            this.segmentActual = segmentActual;
            this.passed = passed;
        }
    }

    private final List<TestRecord> records = new ArrayList<>();
    private int testCounter = 0;

    public static void main(String[] args) {
        String baseDir = resolveBaseDir();
        TestRunner runner = new TestRunner();
        runner.runAllTests();
        runner.writeCsvReports(baseDir);
        runner.printSummary();
        if (runner.getFailedCount() > 0) {
            System.exit(1);
        }
    }

    private static String resolveBaseDir() {
        File testsDir = new File("tests");
        if (testsDir.exists() && testsDir.isDirectory()) {
            return ".";
        }
        File nested = new File("RangeSumQueryEngine/tests");
        if (nested.exists() && nested.isDirectory()) {
            return "RangeSumQueryEngine";
        }
        return ".";
    }

    private String nextId() {
        testCounter++;
        return String.format("TC-%03d", testCounter);
    }

    public void runAllTests() {
        testEmptyInput();
        testSingleElement();
        testWorkedExample();
        testFullRangeAndBoundaries();
        testSingleElementQueries();
        testNegativeReadings();
        testDuplicateValues();
        testZeroValues();
        testLargeNumericalValues();
        testRepeatedAndBoundaryUpdates();
        testMultipleQueriesAfterUpdates();
        testInvalidIndicesAndRanges();
        testNullInputValidation();
        testRandomizedDifferentialSequences();
    }

    private void testEmptyInput() {
        long[] empty = new long[0];
        BruteForce bf = new BruteForce(empty);
        PrefixSum ps = new PrefixSum(empty);
        FenwickTree ft = new FenwickTree(empty);
        SegmentTree st = new SegmentTree(empty);

        boolean sizeMatch = (bf.size() == 0 && ps.size() == 0 && ft.size() == 0 && st.size() == 0);
        records.add(new TestRecord(
                nextId(),
                "1. Empty Input",
                "[]",
                "SIZE()",
                "0",
                String.valueOf(ps.size()),
                String.valueOf(ft.size()),
                String.valueOf(st.size()),
                sizeMatch));

        verifyQueryException("1. Empty Input", "[]", "RANGE_SUM(0, 0)", empty, 0, 0,
                IllegalArgumentException.class);
        verifyUpdateException("1. Empty Input", "[]", "POINT_UPDATE(0, 10)", empty, 0, 10L,
                IllegalArgumentException.class);
    }

    private void testSingleElement() {
        long[] arr = {42L};
        verifyQuery("2. Single-Element Input", arr, 0, 0);
        verifySequence("2. Single-Element Input", arr, new long[][] {
            {1, 0, -15}, // update index 0 to -15
            {0, 0, 0},   // query [0, 0]
            {1, 0, 0},   // update index 0 to 0
            {0, 0, 0}    // query [0, 0]
        });
    }

    private void testWorkedExample() {
        long[] arr = {10L, 20L, 30L, 40L, 50L};
        BruteForce bf = new BruteForce(arr);
        PrefixSum ps = new PrefixSum(arr);
        FenwickTree ft = new FenwickTree(arr);
        SegmentTree st = new SegmentTree(arr);

        recordQueryStep("Worked Example", Arrays.toString(arr), "RANGE_SUM(1, 3)", bf, ps, ft, st, 1, 3);

        bf.pointUpdate(2, 35L);
        ps.pointUpdate(2, 35L);
        ft.pointUpdate(2, 35L);
        st.pointUpdate(2, 35L);
        boolean arraysMatch = Arrays.equals(bf.toArray(), ps.toArray())
                && Arrays.equals(bf.toArray(), ft.toArray())
                && Arrays.equals(bf.toArray(), st.toArray());
        records.add(new TestRecord(
                nextId(),
                "Worked Example",
                "[10, 20, 30, 40, 50]",
                "POINT_UPDATE(2, 35)",
                Arrays.toString(bf.toArray()),
                Arrays.toString(ps.toArray()),
                Arrays.toString(ft.toArray()),
                Arrays.toString(st.toArray()),
                arraysMatch));

        recordQueryStep("Worked Example", "[10, 20, 35, 40, 50]", "RANGE_SUM(1, 3)", bf, ps, ft, st, 1, 3);
        recordQueryStep("Worked Example", "[10, 20, 35, 40, 50]", "RANGE_SUM(0, 4)", bf, ps, ft, st, 0, 4);
    }

    private void testFullRangeAndBoundaries() {
        long[] arr = {12L, 25L, 7L, 19L, 33L, 8L};
        verifyQuery("3. Full-Range Query", arr, 0, arr.length - 1);
        verifyQuery("5. First and Last Index", arr, 0, 0);
        verifyQuery("5. First and Last Index", arr, arr.length - 1, arr.length - 1);
        verifyQuery("5. First and Last Index", arr, 0, 1);
        verifyQuery("5. First and Last Index", arr, arr.length - 2, arr.length - 1);
    }

    private void testSingleElementQueries() {
        long[] arr = {5L, 15L, 25L, 35L, 45L};
        for (int i = 0; i < arr.length; i++) {
            verifyQuery("4. Single-Element Query", arr, i, i);
        }
    }

    private void testNegativeReadings() {
        long[] arr = {-10L, -25L, 15L, -5L, 0L, -40L, 30L};
        verifyQuery("6. Negative Readings", arr, 0, 6);
        verifyQuery("6. Negative Readings", arr, 0, 3);
        verifyQuery("6. Negative Readings", arr, 2, 5);
        verifySequence("6. Negative Readings", arr, new long[][] {
            {1, 2, -100},
            {0, 0, 6},
            {1, 5, 50},
            {0, 3, 6}
        });
    }

    private void testDuplicateValues() {
        long[] arr = {25L, 25L, 25L, 25L, 25L, 25L};
        verifyQuery("7. Duplicate Values", arr, 0, 5);
        verifyQuery("7. Duplicate Values", arr, 2, 4);
        verifySequence("7. Duplicate Values", arr, new long[][] {
            {1, 3, 25}, // same value update
            {0, 0, 5},
            {1, 3, 100},
            {0, 2, 4}
        });
    }

    private void testZeroValues() {
        long[] zeros = {0L, 0L, 0L, 0L, 0L};
        verifyQuery("8. Zero Values", zeros, 0, 4);
        verifyQuery("8. Zero Values", zeros, 1, 3);
        verifySequence("8. Zero Values", zeros, new long[][] {
            {1, 2, 75},
            {0, 0, 4},
            {1, 2, 0},
            {0, 0, 4}
        });
    }

    private void testLargeNumericalValues() {
        // Exceeds 32-bit int max (2,147,483,647) to validate 64-bit long arithmetic
        long[] large = {3_000_000_000L, 4_500_000_000L, -1_200_000_000L, 9_000_000_000L, 2_500_000_000L};
        verifyQuery("9. Large Numerical Values", large, 0, 4);
        verifyQuery("9. Large Numerical Values", large, 1, 3);
        verifySequence("9. Large Numerical Values", large, new long[][] {
            {1, 2, 10_000_000_000L},
            {0, 0, 4},
            {1, 0, -5_000_000_000L},
            {0, 0, 2}
        });
    }

    private void testRepeatedAndBoundaryUpdates() {
        long[] arr = {100L, 200L, 300L, 400L, 500L, 600L};
        verifySequence("10. Repeated Updates", arr, new long[][] {
            {1, 2, 310},
            {1, 2, 320},
            {1, 2, -50},
            {1, 2, 0},
            {0, 0, 5},
            {0, 2, 2}
        });

        verifySequence("11. Boundary Updates", arr, new long[][] {
            {1, 0, 999},
            {0, 0, 5},
            {1, 5, -999},
            {0, 0, 5},
            {0, 0, 0},
            {0, 5, 5}
        });
    }

    private void testMultipleQueriesAfterUpdates() {
        long[] arr = {14L, 28L, 3L, 91L, 42L, 17L, 64L, 8L};
        verifySequence("12. Multiple Queries After Updates", arr, new long[][] {
            {1, 0, 50},
            {1, 4, -12},
            {1, 7, 100},
            {0, 0, 7},
            {0, 0, 3},
            {0, 3, 6},
            {0, 4, 7},
            {0, 1, 5}
        });
    }

    private void testInvalidIndicesAndRanges() {
        long[] arr = {10L, 20L, 30L, 40L};
        verifyQueryException("13. Invalid Indices", Arrays.toString(arr), "RANGE_SUM(-1, 2)",
                arr, -1, 2, IndexOutOfBoundsException.class);
        verifyQueryException("13. Invalid Indices", Arrays.toString(arr), "RANGE_SUM(0, 4)",
                arr, 0, 4, IndexOutOfBoundsException.class);
        verifyQueryException("13. Invalid Indices", Arrays.toString(arr), "RANGE_SUM(5, 6)",
                arr, 5, 6, IndexOutOfBoundsException.class);
        verifyUpdateException("13. Invalid Indices", Arrays.toString(arr), "POINT_UPDATE(-1, 99)",
                arr, -1, 99L, IndexOutOfBoundsException.class);
        verifyUpdateException("13. Invalid Indices", Arrays.toString(arr), "POINT_UPDATE(4, 99)",
                arr, 4, 99L, IndexOutOfBoundsException.class);

        verifyQueryException("14. Invalid Ranges", Arrays.toString(arr), "RANGE_SUM(3, 1)",
                arr, 3, 1, IllegalArgumentException.class);
        verifyQueryException("14. Invalid Ranges", Arrays.toString(arr), "RANGE_SUM(2, 0)",
                arr, 2, 0, IllegalArgumentException.class);
    }

    private void testNullInputValidation() {
        String psRes = captureConstructorNull(1);
        String ftRes = captureConstructorNull(2);
        String stRes = captureConstructorNull(3);
        String bfRes = captureConstructorNull(4);
        boolean ok = "IllegalArgumentException".equals(bfRes)
                && bfRes.equals(psRes)
                && bfRes.equals(ftRes)
                && bfRes.equals(stRes);
        records.add(new TestRecord(
                nextId(),
                "Null Input Validation",
                "null",
                "CONSTRUCT(null)",
                "IllegalArgumentException",
                psRes,
                ftRes,
                stRes,
                ok));
    }

    private String captureConstructorNull(int type) {
        try {
            switch (type) {
                case 1:
                    new PrefixSum(null);
                    break;
                case 2:
                    new FenwickTree(null);
                    break;
                case 3:
                    new SegmentTree(null);
                    break;
                default:
                    new BruteForce(null);
            }
            return "NO_EXCEPTION";
        } catch (RuntimeException e) {
            return e.getClass().getSimpleName();
        }
    }

    private void testRandomizedDifferentialSequences() {
        Random rng = new Random(FIXED_SEED);
        int[] sizes = {1, 2, 17, 128, 1000};
        int opsPerSize = 2000;

        for (int n : sizes) {
            long[] initial = new long[n];
            for (int i = 0; i < n; i++) {
                initial[i] = rng.nextInt(20001) - 10000; // [-10000, 10000]
            }

            BruteForce bf = new BruteForce(initial);
            PrefixSum ps = new PrefixSum(initial);
            FenwickTree ft = new FenwickTree(initial);
            SegmentTree st = new SegmentTree(initial);

            int mismatches = 0;
            int queryCount = 0;
            int updateCount = 0;

            for (int op = 0; op < opsPerSize; op++) {
                boolean isQuery = rng.nextBoolean();
                if (isQuery) {
                    int a = rng.nextInt(n);
                    int b = rng.nextInt(n);
                    int left = Math.min(a, b);
                    int right = Math.max(a, b);
                    long exp = bf.rangeSum(left, right);
                    long p = ps.rangeSum(left, right);
                    long f = ft.rangeSum(left, right);
                    long s = st.rangeSum(left, right);
                    if (p != exp || f != exp || s != exp) {
                        mismatches++;
                    }
                    queryCount++;
                } else {
                    int idx = rng.nextInt(n);
                    long val = rng.nextInt(200001) - 100000;
                    bf.pointUpdate(idx, val);
                    ps.pointUpdate(idx, val);
                    ft.pointUpdate(idx, val);
                    st.pointUpdate(idx, val);
                    updateCount++;
                }
            }

            // Final full-range check after all updates
            long finalExp = bf.rangeSum(0, n - 1);
            long finalPs = ps.rangeSum(0, n - 1);
            long finalFt = ft.rangeSum(0, n - 1);
            long finalSt = st.rangeSum(0, n - 1);
            if (finalPs != finalExp || finalFt != finalExp || finalSt != finalExp) {
                mismatches++;
            }

            boolean passed = (mismatches == 0);
            records.add(new TestRecord(
                    nextId(),
                    "15. Randomized Sequences",
                    "seed=" + FIXED_SEED + "; n=" + n,
                    opsPerSize + " random ops (" + queryCount + " queries, " + updateCount + " updates) + final full sum",
                    "0 mismatches (final=" + finalExp + ")",
                    "final=" + finalPs + (mismatches == 0 ? " (0 mismatches)" : " (mismatches=" + mismatches + ")"),
                    "final=" + finalFt + (mismatches == 0 ? " (0 mismatches)" : " (mismatches=" + mismatches + ")"),
                    "final=" + finalSt + (mismatches == 0 ? " (0 mismatches)" : " (mismatches=" + mismatches + ")"),
                    passed));
        }
    }

    private void verifyQuery(String category, long[] arr, int left, int right) {
        BruteForce bf = new BruteForce(arr);
        PrefixSum ps = new PrefixSum(arr);
        FenwickTree ft = new FenwickTree(arr);
        SegmentTree st = new SegmentTree(arr);
        recordQueryStep(category, Arrays.toString(arr),
                String.format("RANGE_SUM(%d, %d)", left, right), bf, ps, ft, st, left, right);
    }

    private void recordQueryStep(
            String category,
            String inputDesc,
            String opDesc,
            BruteForce bf,
            PrefixSum ps,
            FenwickTree ft,
            SegmentTree st,
            int left,
            int right) {
        long exp = bf.rangeSum(left, right);
        long p = ps.rangeSum(left, right);
        long f = ft.rangeSum(left, right);
        long s = st.rangeSum(left, right);
        boolean passed = (p == exp && f == exp && s == exp);
        records.add(new TestRecord(
                nextId(),
                category,
                inputDesc,
                opDesc,
                String.valueOf(exp),
                String.valueOf(p),
                String.valueOf(f),
                String.valueOf(s),
                passed));
    }

    /**
     * Executes a sequence of operations: {0, L, R} = RANGE_SUM(L, R), {1, idx, val} = POINT_UPDATE(idx, val).
     */
    private void verifySequence(String category, long[] initial, long[][] ops) {
        BruteForce bf = new BruteForce(initial);
        PrefixSum ps = new PrefixSum(initial);
        FenwickTree ft = new FenwickTree(initial);
        SegmentTree st = new SegmentTree(initial);

        for (long[] op : ops) {
            if (op[0] == 0) {
                int l = (int) op[1];
                int r = (int) op[2];
                recordQueryStep(category, Arrays.toString(bf.toArray()),
                        String.format("RANGE_SUM(%d, %d)", l, r), bf, ps, ft, st, l, r);
            } else {
                int idx = (int) op[1];
                long val = op[2];
                String before = Arrays.toString(bf.toArray());
                bf.pointUpdate(idx, val);
                ps.pointUpdate(idx, val);
                ft.pointUpdate(idx, val);
                st.pointUpdate(idx, val);
                boolean ok = Arrays.equals(bf.toArray(), ps.toArray())
                        && Arrays.equals(bf.toArray(), ft.toArray())
                        && Arrays.equals(bf.toArray(), st.toArray());
                records.add(new TestRecord(
                        nextId(),
                        category,
                        before,
                        String.format("POINT_UPDATE(%d, %d)", idx, val),
                        Arrays.toString(bf.toArray()),
                        Arrays.toString(ps.toArray()),
                        Arrays.toString(ft.toArray()),
                        Arrays.toString(st.toArray()),
                        ok));
            }
        }
    }

    private void verifyQueryException(
            String category,
            String inputDesc,
            String opDesc,
            long[] arr,
            int left,
            int right,
            Class<? extends RuntimeException> expectedEx) {
        String bfRes = captureQueryException(new BruteForce(arr), left, right);
        String psRes = captureQueryException(new PrefixSum(arr), left, right);
        String ftRes = captureQueryException(new FenwickTree(arr), left, right);
        String stRes = captureQueryException(new SegmentTree(arr), left, right);
        String expName = expectedEx.getSimpleName();
        boolean ok = expName.equals(bfRes) && expName.equals(psRes)
                && expName.equals(ftRes) && expName.equals(stRes);
        records.add(new TestRecord(
                nextId(), category, inputDesc, opDesc, expName, psRes, ftRes, stRes, ok));
    }

    private void verifyUpdateException(
            String category,
            String inputDesc,
            String opDesc,
            long[] arr,
            int index,
            long val,
            Class<? extends RuntimeException> expectedEx) {
        String bfRes = captureUpdateException(new BruteForce(arr), index, val);
        String psRes = captureUpdateException(new PrefixSum(arr), index, val);
        String ftRes = captureUpdateException(new FenwickTree(arr), index, val);
        String stRes = captureUpdateException(new SegmentTree(arr), index, val);
        String expName = expectedEx.getSimpleName();
        boolean ok = expName.equals(bfRes) && expName.equals(psRes)
                && expName.equals(ftRes) && expName.equals(stRes);
        records.add(new TestRecord(
                nextId(), category, inputDesc, opDesc, expName, psRes, ftRes, stRes, ok));
    }

    private String captureQueryException(RangeSumEngine engine, int left, int right) {
        try {
            long val = engine.rangeSum(left, right);
            return "NO_EXCEPTION(" + val + ")";
        } catch (RuntimeException e) {
            return e.getClass().getSimpleName();
        }
    }

    private String captureUpdateException(RangeSumEngine engine, int index, long val) {
        try {
            engine.pointUpdate(index, val);
            return "NO_EXCEPTION";
        } catch (RuntimeException e) {
            return e.getClass().getSimpleName();
        }
    }

    private void writeCsvReports(String baseDir) {
        File testsDir = new File(baseDir, "tests");
        if (!testsDir.exists()) {
            testsDir.mkdirs();
        }

        File casesFile = new File(testsDir, "test-cases.csv");
        File resultsFile = new File(testsDir, "test-results.csv");

        try (PrintWriter casesOut = new PrintWriter(new BufferedWriter(new FileWriter(casesFile)));
             PrintWriter resultsOut = new PrintWriter(new BufferedWriter(new FileWriter(resultsFile)))) {

            casesOut.println("Test_ID,Category,Input,Operation,Expected_Result");
            resultsOut.println("Test_ID,Category,Input,Operation,Expected_Result,PrefixSum_Actual,FenwickTree_Actual,SegmentTree_Actual,Status");

            for (TestRecord r : records) {
                casesOut.printf("%s,%s,%s,%s,%s%n",
                        csv(r.testId), csv(r.category), csv(r.inputDesc), csv(r.operationDesc), csv(r.expected));

                resultsOut.printf("%s,%s,%s,%s,%s,%s,%s,%s,%s%n",
                        csv(r.testId), csv(r.category), csv(r.inputDesc), csv(r.operationDesc),
                        csv(r.expected), csv(r.prefixActual), csv(r.fenwickActual), csv(r.segmentActual),
                        r.passed ? "PASS" : "FAIL");
            }
        } catch (IOException e) {
            throw new RuntimeException("Failed to write test CSV files: " + e.getMessage(), e);
        }
    }

    private static String csv(String value) {
        if (value == null) {
            return "\"\"";
        }
        String escaped = value.replace("\"", "\"\"");
        return "\"" + escaped + "\"";
    }

    public int getFailedCount() {
        int failed = 0;
        for (TestRecord r : records) {
            if (!r.passed) {
                failed++;
            }
        }
        return failed;
    }

    private void printSummary() {
        int total = records.size();
        int failed = getFailedCount();
        int passed = total - failed;

        System.out.println("==========================================================");
        System.out.println("  CASE STUDY 61 - CORRECTNESS VALIDATION SUMMARY");
        System.out.println("==========================================================");
        for (TestRecord r : records) {
            System.out.printf("%-7s | %-30s | %-28s | %-6s%n",
                    r.testId,
                    truncate(r.category, 30),
                    truncate(r.operationDesc, 28),
                    r.passed ? "PASS" : "FAIL");
        }
        System.out.println("----------------------------------------------------------");
        System.out.printf("Total Test Cases: %d | Passed: %d | Failed: %d%n", total, passed, failed);
        System.out.println("CSV logs written to tests/test-cases.csv and tests/test-results.csv");
    }

    private static String truncate(String s, int maxLen) {
        if (s.length() <= maxLen) {
            return s;
        }
        return s.substring(0, maxLen - 3) + "...";
    }
}
