#include<stdio.h>
void fun(int arr[]){
    int temp = arr[0];      /* Array operats in function by pass by reference */
    arr[0] = arr[1];
    arr[1] = temp;
}
int main(){
    //int arr[5] = { 1,2,3,4,5}; 
    int arr[2] = {2,9};//swap by array in function

    printf("%d %d\n",arr[0],arr[1]);
    fun(arr);
    printf("%d %d",arr[0],arr[1]);
    
    return 0;
}