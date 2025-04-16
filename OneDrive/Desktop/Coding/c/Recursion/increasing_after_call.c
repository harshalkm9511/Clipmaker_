#include<stdio.h>
void increasing(int n){
    if(n==0) return;
    increasing(n-1);
    printf("%d\n",n);
    return;
}
int main(){
    int n;
    printf("Enter the number :");
    scanf("%d",&n);
    increasing(n);
    
    return 0;

    
}
// #include<stdio.h>
// void dicreasing(int n){
//     if(n==0) return;
//     printf("%d\n",n);
//     dicreasing(n-1);
//     return;
// }
// int main(){
//     int n;
//     printf("Enter the number :");
//     scanf("%d",&n);
//      dicreasing(n);
//     return 0;
// }