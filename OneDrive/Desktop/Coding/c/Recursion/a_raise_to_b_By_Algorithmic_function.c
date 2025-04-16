#include<stdio.h>
int power(int a, int b){
    if(b==0) return 1;
    int p = power(a,b/2);
    
    if(b%2==0) return p*p;
    else return a*p*p;

}
int main(){
    int a,b;
    printf("Enter the base :");
    scanf("%d",&a);
    printf("Enter the power : ");
    scanf("%d",&b);
    int ans = power(a,b);
    printf("%d",ans);
    return 0;
}


// #include<stdio.h>
// int powerlog(int a, int b){
//     if(b==0) return 1;
//     int power = powerlog(a,b/2);
//     if(b%2==0) return power*power;
//     else return a*power*power;

// }
// int main(){
//     int a,b;
//     printf("Enter the base :");
//     scanf("%d",&a);
//     printf("Enter the power :");
//     scanf("%d",&b);
//     int ans = powerlog(a,b);
//     printf("%d",ans);
//     return 0;

// }