#include<stdio.h>
int main(){
    int n;
    printf("Enter the number :");
    scanf("%d",&n);
    int a = 0;
    int b = 1;
    int sum = 0;
    // printf("The 1 th fibonacci number is 1\n");
    // printf("The 2 nd fibonacci number is 2\n"); 
    for(int i = 1; i<=n; i++){
        sum = a+b;
        a = b;
        b = sum;

    

    printf("The %d th fibonacci number is %d\n",i,sum);
    }  
   
    return 0;
}