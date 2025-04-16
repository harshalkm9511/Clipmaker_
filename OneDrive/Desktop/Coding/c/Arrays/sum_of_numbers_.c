#include<stdio.h>
int main(){
    int arr[5];
    int sum =0;
    for(int i=0; i<=4; i++){
        printf("print the number %d :",i+1);
        scanf("%d",&arr[i]);
        sum += arr[i];
    }
    printf("%d",sum);
    return 0;
    

}