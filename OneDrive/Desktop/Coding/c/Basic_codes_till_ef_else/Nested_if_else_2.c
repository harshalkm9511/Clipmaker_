#include<stdio.h>
int main(){
    int a,b,c;
    printf("Enter the first number:");
    scanf("%d",&a);
    printf("Enter the second number:");
    scanf("%d",&b);
    printf("Enter the third number:");
    scanf("%d",&c);
    if(a>b){
        if(a>c){
            printf("The number %d is greater than other both numbers",a);
            
        }
        else{printf("the number %d is greater than other both numbers",c);}
    }
    else if(b>a){
        if(b>c){
            printf("The number %d is greater than other both numbers",b);
        }
        else{printf("the number %d is greater than other both numbers",c);}
    }
    else{
        printf("The number %d is greater than other both numbers",c);
    }
    return 0;
}
