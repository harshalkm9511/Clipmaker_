// #include<stdio.h>
// int fibo(int n){
//     if(n<=2) return n;
//     return fibo(n-1) + fibo(n-2);

// }
// int main(){
//     int n;
//     printf("Enter the number :");
//     scanf("%d",&n);
//     int ans = fibo(n);
//     printf("%d",ans);
//     return 0;
// }
#include<stdio.h>
int fibonacci(int n){
    if(n<=2) return n;
    return fibonacci(n-1)+fibonacci(n-2);
}
int main(){
    int n;
    printf("Enter the number :");
    scanf("%d",&n);
    int ans = fibonacci(n);
    printf("%d",ans);
    return 0;
}
