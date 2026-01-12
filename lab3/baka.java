public class Recursion {
    public long gNaive(int i){
        if (i == 0){
            return 0;
        }
        if (i == 1){
            return 1;
        }
        return 2 * gNaive(i - 1) + 5 * gNaive(i - 2);
    }


    public long gTail(int i) {
        return gTailHelper(i, 1, 0);
    }

    private long gTailHelper(int i, long giMinusOne, long giMinusTwo) {
        if (i == 0) return giMinusTwo; // g(0)
        if (i == 1) return giMinusOne; // g(1)

        long next = 2 * giMinusOne + 5 * giMinusTwo;
        return gTailHelper(i - 1, next, giMinusOne);
    }
}