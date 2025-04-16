// WAP to print the sum and reverse of the given number 

#include<stdio.h>
int main(){
    int n;
    printf("Enter the number ;");
    scanf("%d",&n);

    int ld =0;
    int sum =0;
    int r=0;
    while(n>0){
        ld=n%10;
        sum = sum+ld;
        r = r*10+ld;
        n = n/10;
    }
    printf("The sum of the given number is : %d and reverse is : %d ",sum,r);

    return 0;
}