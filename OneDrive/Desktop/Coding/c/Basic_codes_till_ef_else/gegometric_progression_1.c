#include<stdio.h>
int main(){
    int n;
    printf("Enter the number :");
    scanf("%d",&n);
    
    //1 ,2 ,4 ,8 ,16 ,...
    //d=2 
    int a=1;
    for(int i=1; i<=n; i++){
        printf("%d\n",a);
        a=a*2;
    }
    return 0;
}