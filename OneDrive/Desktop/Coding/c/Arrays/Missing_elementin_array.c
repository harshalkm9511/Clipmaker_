#include<stdio.h>
int main(){
    int arr[99];
    for(int i=0; i<= 98;i++){
        printf("Enter number :");
        scanf("%d",&arr[i]);
    }
    int sum =0;
    for(int i=0; i<=98; i++){
        sum += arr[i];
    }
    int sum2 = (100*(100+1))/2;
    int element = sum2 - sum;
    return 0;
}