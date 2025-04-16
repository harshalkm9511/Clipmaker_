#include<stdio.h>         //for integer values
int main(){
    int n;
    printf("Enter the number :");
    scanf("%d",&n);
    switch(n){
        case 2:
        printf("The value is 2");
        break;
        case 3:
        printf("The value is 3");
        break;
        case 4:
        printf("The value is 4");
        break;
        default:
        printf("Nothing match");
    }
    return 0;
}