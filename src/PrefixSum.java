import java.util.Arrays;

/**
 * Static Prefix Sum implementation with O(n) preprocessing, O(1) range-sum queries,
 * and O(n) point updates via suffix rebuilding of the prefix array.
 *
 * <p>Uses 0-based inclusive public indexing while storing a prefix array of length
 * {@code n + 1} where {@code prefix[0] = 0} and {@code prefix[i + 1]} equals the sum
 * of {@code data[0..i]}.
 */
public class PrefixSum implements RangeSumEngine {

    private final long[] data;
    private final long[] prefix;

    /**
     * Constructs a PrefixSum engine and builds the prefix array in O(n) time.
     *
     * @param initialReadings initial sequence of readings (must not be {@code null})
     * @throws IllegalArgumentException if {@code initialReadings} is {@code null}
     */
    public PrefixSum(long[] initialReadings) {
        if (initialReadings == null) {
            throw new IllegalArgumentException("Input readings array must not be null.");
        }
        this.data = Arrays.copyOf(initialReadings, initialReadings.length);
        this.prefix = new long[data.length + 1];
        buildPrefixFrom(0);
    }

    /**
     * Recomputes prefix sums starting at {@code startIndex} through {@code data.length - 1}.
     * Time complexity: O(n - startIndex), which is O(n) in the worst case.
     */
    private void buildPrefixFrom(int startIndex) {
        for (int i = startIndex; i < data.length; i++) {
            prefix[i + 1] = prefix[i] + data[i];
        }
    }

    @Override
    public long rangeSum(int left, int right) {
        validateRange(left, right);
        // Sum of [left, right] = sum(0..right) - sum(0..left-1)
        return prefix[right + 1] - prefix[left];
    }

    @Override
    public void pointUpdate(int index, long newValue) {
        validateIndex(index);
        data[index] = newValue;
        // Rebuild prefix sums from the modified index onward
        buildPrefixFrom(index);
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
        return "Prefix Sum";
    }

    @Override
    public long getAuxiliaryMemoryBytes() {
        return ((long) data.length + (long) prefix.length) * Long.BYTES;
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
