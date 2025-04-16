#include<stdio.h>
#include<limits.h>
int main(){
    int arr[5];
    for(int i=0; i<=4; i++){
        printf("Enter the %d number :",i+1);
        scanf("%d",&arr[i]);
    }
   // int min = INT_MIN;    Use for maxinum
    int min = arr[0];     //  use for minimum
    for(int i=0;i<=4; i++){
        if(min > arr[i]) min = arr[i];
        
    }
    printf("%d",min);
    return 0;
}
