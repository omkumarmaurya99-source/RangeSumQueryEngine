import java.util.Arrays;

/**
 * Fenwick Tree (Binary Indexed Tree) implementation for dynamic range-sum queries
 * and point assignment updates.
 *
 * <p>Public methods expose 0-based inclusive indexing, whereas the internal BIT array
 * {@code tree} uses 1-based indexing of length {@code n + 1}. The low-bit operation
 * {@code i & -i} isolates the lowest set bit of index {@code i}, determining the
 * responsibility span of {@code tree[i]} and the step size for prefix traversal and
 * ancestor propagation.
 */
public class FenwickTree implements RangeSumEngine {

    private final long[] data;
    private final long[] tree;

    /**
     * Constructs a FenwickTree using repeated delta additions in O(n log n) time.
     *
     * @param initialReadings initial sequence of readings (must not be {@code null})
     * @throws IllegalArgumentException if {@code initialReadings} is {@code null}
     */
    public FenwickTree(long[] initialReadings) {
        if (initialReadings == null) {
            throw new IllegalArgumentException("Input readings array must not be null.");
        }
        this.data = Arrays.copyOf(initialReadings, initialReadings.length);
        this.tree = new long[data.length + 1];
        for (int i = 0; i < data.length; i++) {
            addInternal(i, data[i]);
        }
    }

    /**
     * Propagates an additive {@code delta} starting at 0-based {@code index}.
     * Translates to 1-based index {@code i = index + 1} and climbs the tree
     * via {@code i += (i & -i)} until {@code i > data.length}.
     */
    private void addInternal(int index, long delta) {
        int i = index + 1;
        while (i <= data.length) {
            tree[i] += delta;
            i += (i & -i);
        }
    }

    /**
     * Computes the inclusive prefix sum over {@code [0, index]} in O(log n) time.
     *
     * @param index 0-based inclusive upper bound
     * @return sum of readings from {@code 0} through {@code index}
     * @throws IllegalArgumentException  if the dataset is empty
     * @throws IndexOutOfBoundsException if {@code index} is out of bounds
     */
    public long prefixSum(int index) {
        validateIndex(index);
        long sum = 0L;
        int i = index + 1;
        while (i > 0) {
            sum += tree[i];
            i -= (i & -i);
        }
        return sum;
    }

    @Override
    public long rangeSum(int left, int right) {
        validateRange(left, right);
        if (left == 0) {
            return prefixSum(right);
        }
        return prefixSum(right) - prefixSum(left - 1);
    }

    @Override
    public void pointUpdate(int index, long newValue) {
        validateIndex(index);
        long delta = newValue - data[index];
        data[index] = newValue;
        addInternal(index, delta);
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
        return "Fenwick Tree";
    }

    @Override
    public long getAuxiliaryMemoryBytes() {
        return ((long) data.length + (long) tree.length) * Long.BYTES;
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
