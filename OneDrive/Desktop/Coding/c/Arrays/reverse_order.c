/*#include<stdio.h>
int main(){
    int arr[5];
    for(int i=0; i<=4; i++){
        printf("Enter number :");
        scanf("%d",&arr[i]);
    }
    int brr[5];
    for(int i=0; i<=4; i++){
        brr[i] = arr[4-i]; 
    }
    for(int i=0; i<=4; i++){
        printf("%d\n",brr[i]);
    }
    return 0;
} */

/*REVERSE THE ELEMENT OF ARRAY IN SAME ARRAY USING OTHER ARRAY*/

#include<stdio.h>
int main(){
    int arr[5];
    for(int i=0; i<=4; i++){
        printf("Enter number :");
        scanf("%d",&arr[i]);
    }
    int brr[5];
    for(int i=0; i<=4; i++){
        brr[i] = arr[4-i]; 
    }
    for(int i=0; i<=4; i++){
        arr[i] = brr[i]; 
    }
    for(int i=0; i<=4; i++){
        printf("%d\n",arr[i]);
    }
    return 0;
}