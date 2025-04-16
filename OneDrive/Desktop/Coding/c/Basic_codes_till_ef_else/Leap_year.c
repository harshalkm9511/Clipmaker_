#include<stdio.h>
int main(){
    int n;
    printf("Enter the year year :");
    scanf("%d",&n);
    if(n%4==0){
        printf("The year is leap year ");
    }
    else{
        printf("The year is not leat year ");
        return 0;

    }
}