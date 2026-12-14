import java.util.Arrays;

/**
 * Array-based Segment Tree implementation for dynamic range-sum queries and
 * point assignment updates.
 *
 * <p>Uses a conventional 1-indexed binary tree layout of size {@code 4 * n}.
 * Node {@code u} covering {@code [start, end]} has left child {@code 2 * u} covering
 * {@code [start, mid]} and right child {@code 2 * u + 1} covering {@code [mid + 1, end]}.
 * Construction executes in O(n) time; range queries and point updates execute in O(log n).
 */
public class SegmentTree implements RangeSumEngine {

    private final long[] data;
    private final long[] tree;

    /**
     * Constructs a SegmentTree and builds all internal nodes recursively in O(n) time.
     *
     * @param initialReadings initial sequence of readings (must not be {@code null})
     * @throws IllegalArgumentException if {@code initialReadings} is {@code null}
     */
    public SegmentTree(long[] initialReadings) {
        if (initialReadings == null) {
            throw new IllegalArgumentException("Input readings array must not be null.");
        }
        this.data = Arrays.copyOf(initialReadings, initialReadings.length);
        if (data.length == 0) {
            this.tree = new long[0];
        } else {
            this.tree = new long[4 * data.length];
            build(1, 0, data.length - 1);
        }
    }

    /**
     * Recursively builds the segment tree for {@code [start, end]} at {@code node}.
     */
    private void build(int node, int start, int end) {
        if (start == end) {
            tree[node] = data[start];
            return;
        }
        int mid = start + (end - start) / 2;
        int leftChild = 2 * node;
        int rightChild = leftChild + 1;
        build(leftChild, start, mid);
        build(rightChild, mid + 1, end);
        tree[node] = tree[leftChild] + tree[rightChild];
    }

    @Override
    public long rangeSum(int left, int right) {
        validateRange(left, right);
        return queryRecursive(1, 0, data.length - 1, left, right);
    }

    /**
     * Handles non-overlapping, complete-overlap, and partial-overlap segments.
     */
    private long queryRecursive(int node, int start, int end, int left, int right) {
        // Non-overlapping segment
        if (right < start || left > end) {
            return 0L;
        }
        // Complete overlap: current node segment lies entirely inside [left, right]
        if (left <= start && end <= right) {
            return tree[node];
        }
        // Partial overlap: split query across left and right children
        int mid = start + (end - start) / 2;
        long leftSum = queryRecursive(2 * node, start, mid, left, right);
        long rightSum = queryRecursive(2 * node + 1, mid + 1, end, left, right);
        return leftSum + rightSum;
    }

    @Override
    public void pointUpdate(int index, long newValue) {
        validateIndex(index);
        data[index] = newValue;
        updateRecursive(1, 0, data.length - 1, index, newValue);
    }

    /**
     * Descends to the leaf corresponding to {@code index} and propagates updated sums upward.
     */
    private void updateRecursive(int node, int start, int end, int index, long newValue) {
        if (start == end) {
            tree[node] = newValue;
            return;
        }
        int mid = start + (end - start) / 2;
        int leftChild = 2 * node;
        int rightChild = leftChild + 1;
        if (index <= mid) {
            updateRecursive(leftChild, start, mid, index, newValue);
        } else {
            updateRecursive(rightChild, mid + 1, end, index, newValue);
        }
        tree[node] = tree[leftChild] + tree[rightChild];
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
        return "Segment Tree";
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
