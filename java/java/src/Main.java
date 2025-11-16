import java.util.*;
public class Main{
    public static void main(String args[]){
        Scanner sc=new Scanner(System.in);
        int age=sc.nextInt();
        String maritalStatus=sc.next();
        System.out.print("Eligibility: ");
        if(age>=30&&maritalStatus.equals("yes")){
            System.out.print("Eligible for insurance");
        }else if(age>=30&&maritalStatus.equals("no")){
            System.out.print("Not eligible - Must be married");
        }else if(age<30&&maritalStatus.equals("yes")){
            System.out.print("Not eligible - Must be above 30");
        }else System.out.print("Not eligible");
        System.out.println();
        sc.close();
    }
}
