import java.util.Arrays;

/**
 * Independent Brute-Force Range Sum implementation serving as the correctness oracle.
 *
 * <p>Stores readings directly in a flat array. Range-sum queries iterate linearly over
 * {@code [left, right]} in O(n) worst-case time, while point updates overwrite the
 * target element in O(1) time.
 */
public class BruteForce implements RangeSumEngine {

    private final long[] data;

    /**
     * Constructs a BruteForce engine from an initial array of daily readings.
     *
     * @param initialReadings initial sequence of readings (must not be {@code null})
     * @throws IllegalArgumentException if {@code initialReadings} is {@code null}
     */
    public BruteForce(long[] initialReadings) {
        if (initialReadings == null) {
            throw new IllegalArgumentException("Input readings array must not be null.");
        }
        this.data = Arrays.copyOf(initialReadings, initialReadings.length);
    }

    @Override
    public long rangeSum(int left, int right) {
        validateRange(left, right);
        long sum = 0L;
        for (int i = left; i <= right; i++) {
            sum += data[i];
        }
        return sum;
    }

    @Override
    public void pointUpdate(int index, long newValue) {
        validateIndex(index);
        data[index] = newValue;
    }

    @Override
    public long get(int index) {
        validateIndex(index);
        return data[index];
    }

    @Override
    public int size() {
        return data.length;
    }

    @Override
    public long[] toArray() {
        return Arrays.copyOf(data, data.length);
    }

    @Override
    public String getAlgorithmName() {
        return "Brute Force (Oracle)";
    }

    @Override
    public long getAuxiliaryMemoryBytes() {
        return (long) data.length * Long.BYTES;
    }

    private void validateRange(int left, int right) {
        if (data.length == 0) {
            throw new IllegalArgumentException("Cannot query an empty readings array.");
        }
        if (left < 0 || left >= data.length || right < 0 || right >= data.length) {
            throw new IndexOutOfBoundsException(
                String.format("Range [%d, %d] is out of bounds for size %d.", left, right, data.length)
            );
        }
        if (left > right) {
            throw new IllegalArgumentException(
                String.format("Invalid range: left (%d) > right (%d).", left, right)
            );
        }
    }

    private void validateIndex(int index) {
        if (data.length == 0) {
            throw new IllegalArgumentException("Cannot access an empty readings array.");
        }
        if (index < 0 || index >= data.length) {
            throw new IndexOutOfBoundsException(
                String.format("Index %d is out of bounds for size %d.", index, data.length)
            );
        }
    }
}
