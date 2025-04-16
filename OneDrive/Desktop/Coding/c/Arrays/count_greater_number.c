#include<stdio.h>
int main(){
    int arr[5];
    for(int i=0; i<=4; i++){
        printf("Enter number :");
        scanf("%d",&arr[i]);
    }
    int x;
    printf("Enter the value :");
    scanf("%d",&x);
    int count =0;
    for(int i=0; i<=4; i++){
        if(arr[i]>x) count++;
    }
    printf("%d",count);
    return 0;
}