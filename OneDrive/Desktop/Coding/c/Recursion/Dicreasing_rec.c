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
//     dicreasing(n);
//     return 0;
// }

#include<stdio.h>
void increasing(int a, int n){
    if(n==0) return;
    printf("%d\n",a);
    increasing(a+1,n-1);
    return;

}
int main(){
    int n;
    printf("Enter the number :");
    scanf("%d",&n);
    increasing(1,n);
    return 0;
}