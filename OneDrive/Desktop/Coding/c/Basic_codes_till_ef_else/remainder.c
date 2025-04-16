#include<stdio.h>
int main(){
    float a,b;
    printf("Enter the devident :");
    scanf("%f",&a);

    printf("Enter the divisor :");
    scanf("%f",&b);

float q;
q =a/b;
float r;
 
 r = a-(b*q);
 printf("The remainder is : %f",r);

 
 return 0;
}