#include<stdio.h>
int main(){
    //100,50,25,....
    //d=1/2
    float n;
    printf("Enter the number :");
    scanf("%f",&n);
    float a=100;
    for(int i=1; i<=n; i++){
        printf("%f\n",a);
        a=a*1/2;
    }
    return 0;
}