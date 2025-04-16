#include<stdio.h>
int main(){
    int n;
    printf("Enter the number ");
    scanf("%d",&n);
    int a=1;
    for(int i=1; i<=n; i++){
        for(int j=1 ; j<=n-i; j++){
            printf("  ");
        }
        int l=65;
        for(int k=1; k<=a; k++){
            char ch=l;
            l++;
            printf("%c ",ch);
        }
        a=a+2;
        printf("\n");
    }
    return 0;
}