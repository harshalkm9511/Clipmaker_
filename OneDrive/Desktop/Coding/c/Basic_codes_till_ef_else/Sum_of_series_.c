#include<stdio.h>
int main(){

    int n;

    printf("Enter the number :");
    scanf("%d",&n);

    int sum=0;
   
        if(n%2==0){
            sum = sum + -n/2;
        }
        else if(n%2!=0){
            sum = sum + -n/2+n;
        }
    
    printf("%d",sum);
    return 0;
    
}