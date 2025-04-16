#include<stdio.h>
int main(){
    int arr[5];
    for(int i=0; i<=4; i++){
        printf("enter the number :");
        scanf("%d",&arr[i]);
    }
    int count1=0;
    int count2=0;
    for(int i=0; i<=4; i++){
        if(i%2==0) count1 += arr[i];
        else count2 += arr[i];
    }
    int diff = count1 - count2;
    printf("Diff : %d",diff);
    return 0;
}