public class Main {
    public static void main(String[] args) {
        // Rekursion.countdown(2);
        // Rekursion.countup(10);
        int[] digits = {1, 0, 1, 1};
        int base = 2;

        // Horner h = new Horner();              //
        // int z = h.hornerRecursive(digits, base);

        Recursion pidor = new Recursion();
        long hui = pidor.gTail(6);
        System.out.println(hui);
    }
}