import java.util.Arrays;
import java.util.Scanner;

/**
 * Interactive Command-Line Interface (CLI) for the Range Sum Query Engine
 * (Case Study 61 - Data Structures and Algorithms II).
 *
 * <p>Allows selecting an algorithm, loading initial readings, performing
 * 0-based inclusive range-sum queries and point updates, viewing updated data,
 * running the worked example, and comparing all engines side by side.
 */
public class Main {

    private static final long[] DEFAULT_READINGS = {10L, 20L, 30L, 40L, 50L};

    private long[] baseReadings;
    private RangeSumEngine activeEngine;
    private int selectedAlgo = 2; // Default: Fenwick Tree

    public Main() {
        this.baseReadings = Arrays.copyOf(DEFAULT_READINGS, DEFAULT_READINGS.length);
        this.activeEngine = createEngine(selectedAlgo, baseReadings);
    }

    public static void main(String[] args) {
        if (args.length > 0 && "--worked-example".equalsIgnoreCase(args[0])) {
            runWorkedExample();
            return;
        }
        new Main().runInteractiveCli();
    }

    private void runInteractiveCli() {
        Scanner scanner = new Scanner(System.in);
        System.out.println("==========================================================");
        System.out.println("  CASE STUDY 61: RANGE SUM QUERY ENGINE (DSA II)");
        System.out.println("  Utility-Meter Daily Readings Investigation CLI");
        System.out.println("==========================================================");
        System.out.println("Initial dataset loaded: " + Arrays.toString(baseReadings));
        System.out.println("Active algorithm: " + activeEngine.getAlgorithmName());

        boolean running = true;
        while (running) {
            printMenu();
            System.out.print("Select option: ");
            String choice = scanner.nextLine().trim();

            switch (choice) {
                case "1":
                    handleSelectAlgorithm(scanner);
                    break;
                case "2":
                    handleLoadReadings(scanner);
                    break;
                case "3":
                    handleRangeSum(scanner);
                    break;
                case "4":
                    handlePointUpdate(scanner);
                    break;
                case "5":
                    handleViewData();
                    break;
                case "6":
                    handleCompareAll(scanner);
                    break;
                case "7":
                    runWorkedExample();
                    break;
                case "0":
                    running = false;
                    System.out.println("Exiting Range Sum Query Engine CLI.");
                    break;
                default:
                    System.out.println("Invalid option. Please enter a number from 0 to 7.");
            }
        }
        scanner.close();
    }

    private void printMenu() {
        System.out.println();
        System.out.println("-------------------- MENU --------------------");
        System.out.println("Active Algorithm : " + activeEngine.getAlgorithmName()
                + " (n = " + activeEngine.size() + ")");
        System.out.println("1. Select Algorithm (Prefix Sum / Fenwick Tree / Segment Tree / Brute Force)");
        System.out.println("2. Load Initial Readings");
        System.out.println("3. Perform RANGE_SUM(L, R)");
        System.out.println("4. Perform POINT_UPDATE(index, newValue)");
        System.out.println("5. View Updated Readings");
        System.out.println("6. Run Side-by-Side Comparison on Current Readings");
        System.out.println("7. Execute Official Worked Example ([10, 20, 30, 40, 50])");
        System.out.println("0. Exit");
        System.out.println("----------------------------------------------");
    }

    private void handleSelectAlgorithm(Scanner scanner) {
        System.out.println("Choose algorithm:");
        System.out.println("  1. Prefix Sum (O(n) build, O(1) query, O(n) update)");
        System.out.println("  2. Fenwick Tree (O(n log n) build, O(log n) query, O(log n) update)");
        System.out.println("  3. Segment Tree (O(n) build, O(log n) query, O(log n) update)");
        System.out.println("  4. Brute Force Oracle (O(n) build, O(n) query, O(1) update)");
        System.out.print("Enter choice (1-4): ");
        try {
            int algo = Integer.parseInt(scanner.nextLine().trim());
            long[] currentState = activeEngine.toArray();
            activeEngine = createEngine(algo, currentState);
            selectedAlgo = algo;
            System.out.println("Switched active algorithm to: " + activeEngine.getAlgorithmName());
        } catch (IllegalArgumentException e) {
            System.out.println("Error selecting algorithm: " + e.getMessage());
        }
    }

    private void handleLoadReadings(Scanner scanner) {
        System.out.println("Enter space-separated integer/long readings (or leave empty for empty array):");
        System.out.print("> ");
        String line = scanner.nextLine().trim();
        try {
            if (line.isEmpty()) {
                baseReadings = new long[0];
            } else {
                String[] tokens = line.split("\\s+");
                long[] parsed = new long[tokens.length];
                for (int i = 0; i < tokens.length; i++) {
                    parsed[i] = Long.parseLong(tokens[i]);
                }
                baseReadings = parsed;
            }
            activeEngine = createEngine(selectedAlgo, baseReadings);
            System.out.println("Loaded " + baseReadings.length + " readings into "
                    + activeEngine.getAlgorithmName() + ".");
        } catch (NumberFormatException e) {
            System.out.println("Invalid numerical input: " + e.getMessage());
        }
    }

    private void handleRangeSum(Scanner scanner) {
        try {
            System.out.print("Enter left index L (0-based inclusive): ");
            int left = Integer.parseInt(scanner.nextLine().trim());
            System.out.print("Enter right index R (0-based inclusive): ");
            int right = Integer.parseInt(scanner.nextLine().trim());

            long startNs = System.nanoTime();
            long result = activeEngine.rangeSum(left, right);
            long elapsedNs = System.nanoTime() - startNs;

            System.out.printf("[%s] RANGE_SUM(%d, %d) = %d (elapsed: %d ns)%n",
                    activeEngine.getAlgorithmName(), left, right, result, elapsedNs);
        } catch (NumberFormatException e) {
            System.out.println("Invalid integer index: " + e.getMessage());
        } catch (RuntimeException e) {
            System.out.println("Query rejected: " + e.getMessage());
        }
    }

    private void handlePointUpdate(Scanner scanner) {
        try {
            System.out.print("Enter target index (0-based): ");
            int index = Integer.parseInt(scanner.nextLine().trim());
            System.out.print("Enter new reading value: ");
            long newValue = Long.parseLong(scanner.nextLine().trim());

            long oldValue = activeEngine.get(index);
            long startNs = System.nanoTime();
            activeEngine.pointUpdate(index, newValue);
            long elapsedNs = System.nanoTime() - startNs;

            System.out.printf("[%s] POINT_UPDATE(%d, %d) succeeded (old=%d, elapsed: %d ns)%n",
                    activeEngine.getAlgorithmName(), index, newValue, oldValue, elapsedNs);
        } catch (NumberFormatException e) {
            System.out.println("Invalid numerical input: " + e.getMessage());
        } catch (RuntimeException e) {
            System.out.println("Update rejected: " + e.getMessage());
        }
    }

    private void handleViewData() {
        long[] current = activeEngine.toArray();
        System.out.println("Current readings (" + current.length + " elements):");
        if (current.length <= 50) {
            System.out.println(Arrays.toString(current));
        } else {
            System.out.print("[");
            for (int i = 0; i < 10; i++) {
                System.out.print(current[i] + ", ");
            }
            System.out.print("..., ");
            for (int i = current.length - 5; i < current.length; i++) {
                System.out.print(current[i] + (i < current.length - 1 ? ", " : ""));
            }
            System.out.println("]");
        }
    }

    private void handleCompareAll(Scanner scanner) {
        long[] snapshot = activeEngine.toArray();
        if (snapshot.length == 0) {
            System.out.println("Cannot run range comparison on an empty dataset.");
            return;
        }
        try {
            System.out.print("Enter query L (0-based): ");
            int left = Integer.parseInt(scanner.nextLine().trim());
            System.out.print("Enter query R (0-based): ");
            int right = Integer.parseInt(scanner.nextLine().trim());

            RangeSumEngine[] engines = {
                new BruteForce(snapshot),
                new PrefixSum(snapshot),
                new FenwickTree(snapshot),
                new SegmentTree(snapshot)
            };

            System.out.println("\n--- Comparison on Current Dataset (n = " + snapshot.length + ") ---");
            System.out.printf("%-22s | %-15s | %-12s | %-14s%n",
                    "Algorithm", "RANGE_SUM", "Time (ns)", "Aux Mem (B)");
            System.out.println("------------------------------------------------------------------------");
            for (RangeSumEngine engine : engines) {
                long t0 = System.nanoTime();
                long ans = engine.rangeSum(left, right);
                long dt = System.nanoTime() - t0;
                System.out.printf("%-22s | %-15d | %-12d | %-14d%n",
                        engine.getAlgorithmName(), ans, dt, engine.getAuxiliaryMemoryBytes());
            }
        } catch (NumberFormatException e) {
            System.out.println("Invalid integer input: " + e.getMessage());
        } catch (RuntimeException e) {
            System.out.println("Comparison failed: " + e.getMessage());
        }
    }

    /**
     * Executes and prints the exact worked example specified in Section 7.
     */
    public static void runWorkedExample() {
        long[] initial = {10L, 20L, 30L, 40L, 50L};
        RangeSumEngine[] engines = {
            new BruteForce(initial),
            new PrefixSum(initial),
            new FenwickTree(initial),
            new SegmentTree(initial)
        };

        System.out.println("=== SECTION 7 WORKED EXAMPLE ===");
        System.out.println("Initial Array: " + Arrays.toString(initial));

        for (RangeSumEngine engine : engines) {
            System.out.println("\nAlgorithm: " + engine.getAlgorithmName());
            long op1 = engine.rangeSum(1, 3);
            System.out.println("  Op 1: RANGE_SUM(1, 3)      -> " + op1 + " (expected: 90)");

            engine.pointUpdate(2, 35L);
            System.out.println("  Op 2: POINT_UPDATE(2, 35)  -> Array: " + Arrays.toString(engine.toArray()));

            long op3 = engine.rangeSum(1, 3);
            System.out.println("  Op 3: RANGE_SUM(1, 3)      -> " + op3 + " (expected: 95)");

            long op4 = engine.rangeSum(0, 4);
            System.out.println("  Op 4: RANGE_SUM(0, 4)      -> " + op4 + " (expected: 155)");
        }
    }

    private static RangeSumEngine createEngine(int choice, long[] readings) {
        switch (choice) {
            case 1:
                return new PrefixSum(readings);
            case 2:
                return new FenwickTree(readings);
            case 3:
                return new SegmentTree(readings);
            case 4:
                return new BruteForce(readings);
            default:
                throw new IllegalArgumentException("Algorithm choice must be 1, 2, 3, or 4.");
        }
    }
}
