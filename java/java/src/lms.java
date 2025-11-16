import java.util.*;

public class lms {
    public static void main(String args[]) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter number of days: ");
        int n = sc.nextInt();
        
        System.out.print("Charge: ");
        if (n <= 1) {
            System.out.println(0);
        } else if (n > 1 && n <= 5) {
            System.out.println(50);
        } else if (n > 5 && n <= 10) {
            System.out.println(100);
        } else if (n > 10 && n <= 15) {
            System.out.println(150);
        } else {
            System.out.println("Membership cancelled");
        }
        
        sc.close();
    }
}