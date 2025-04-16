#include<stdio.h>
void dicreasing_increasing(int n){
    if(n==0) return;
    printf("%d\n",n);
    dicreasing_increasing(n-1);
    printf("%d\n",n);
    return;
}
int main(){
    int n;
    printf("Enter the number :");
    scanf("%d",&n);
    dicreasing_increasing(n);
    return 0;
}