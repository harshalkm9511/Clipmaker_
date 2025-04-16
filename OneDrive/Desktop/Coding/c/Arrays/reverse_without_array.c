// #include<stdio.h>
// void reverse(int arr[]){
//     int i=0;
//     int j=4;
//     while(i<j){   //  OR -> for(int i=0,j=6; i<j; i++,j--)
//     int temp;
//    temp = arr[i]; 
//     arr[i] = arr[j];
//     arr[j] = temp;
//     i++;
//     j--;
// }
    
// }
// int main(){
//     int arr[5] = { 1,2,3,4,5};
//     reverse(arr);
//     for(int i=0; i<=4; i++){
//         printf("%d  ", arr[i]);
//     }
//     return 0;
// }


/*  reverse part of array WITHOUT FUNCTION */

// #include<stdio.h>
// int main(){
//     int arr[7] = {1,2,3,4,5,6,7};
//     for(int i= 2,j=5;i<j;i++,j--){
//         int temp = arr[i];
//         arr[i] = arr[j];
//         arr[j] = temp;
//     }
//     for(int i=0; i<= 6; i++){
//         printf("%d ",arr[i]);
//     }
//     return 0;
// }

/*  reverse part of array WITH FUNCTION */

#include<stdio.h>
void reverse(int arr[],int a,int b){
    int i=a;
    int j=b;
    while(i<j){   //  OR -> for(int i=0,j=6; i<j; i++,j--)
    int temp;
   temp = arr[i]; 
    arr[i] = arr[j];
    arr[j] = temp;
    i++;
    j--;
}
    
}
int main(){
    int arr[5] = { 1,2,3,4,5};
    reverse(arr,1,3);
    for(int i=0; i<=4; i++){
        printf("%d  ", arr[i]);
    }
    return 0;
}