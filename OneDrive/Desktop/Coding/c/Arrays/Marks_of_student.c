#include<stdio.h>
int main(){
    int arr[5];
    for(int i=0; i<=4; i++){
        printf("Enter the marks of roll no %d",i+1);
        scanf("%d",&arr[i]);
    }
    for(int i=0; i<=4; i++){
        if(arr[i]<35) printf("the roll no %d has low marks ",i+1);
        else printf(" all have greater than 35 marks");
        break;
    }
    return 0;
}