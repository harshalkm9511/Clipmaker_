#include<stdio.h>
int main(){

    int p,R,t;
    printf("Enter the principal :");
    scanf("%d",&p);

    printf("Enter the rate :");
    scanf("%d",&R);

    printf("Enter the time :",t);
    scanf("%d",&t);

    int si;
    si = (p*R*t)/100;
    
    printf("The simple intrest is : %d",si);

    return 0;
}