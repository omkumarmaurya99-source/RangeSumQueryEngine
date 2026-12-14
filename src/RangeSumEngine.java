/**
 * Common interface for all Range Sum Query Engine implementations.
 *
 * <p>All public operations use 0-based inclusive indexing and return 64-bit
 * signed {@code long} values for accumulated sums to prevent 32-bit overflow.
 */
public interface RangeSumEngine {

    /**
     * Returns the sum of readings in the inclusive range {@code [left, right]}.
     *
     * @param left  0-based start index (inclusive)
     * @param right 0-based end index (inclusive)
     * @return sum of readings from {@code left} through {@code right}
     * @throws IllegalArgumentException  if the dataset is empty or {@code left > right}
     * @throws IndexOutOfBoundsException if {@code left} or {@code right} is outside {@code [0, size() - 1]}
     */
    long rangeSum(int left, int right);

    /**
     * Replaces the reading at {@code index} with {@code newValue}.
     *
     * @param index    0-based index to update
     * @param newValue new reading value
     * @throws IllegalArgumentException  if the dataset is empty
     * @throws IndexOutOfBoundsException if {@code index} is outside {@code [0, size() - 1]}
     */
    void pointUpdate(int index, long newValue);

    /**
     * Returns the current reading stored at {@code index}.
     *
     * @param index 0-based index
     * @return current reading value
     * @throws IllegalArgumentException  if the dataset is empty
     * @throws IndexOutOfBoundsException if {@code index} is outside {@code [0, size() - 1]}
     */
    long get(int index);

    /**
     * Returns the number of readings managed by this engine.
     *
     * @return dataset size {@code n}
     */
    int size();

    /**
     * Returns a defensive copy of the current array of readings.
     *
     * @return copy of current readings
     */
    long[] toArray();

    /**
     * Returns the human-readable algorithm name.
     *
     * @return algorithm name
     */
    String getAlgorithmName();

    /**
     * Returns the estimated auxiliary array memory footprint in bytes (excluding JVM object headers).
     *
     * @return estimated memory in bytes
     */
    long getAuxiliaryMemoryBytes();
}
