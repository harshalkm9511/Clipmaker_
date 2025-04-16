#include<stdio.h>
#include<stdbool.h> 
int main(){
    int arr[10] = {5, 2, 9, 1, 5, 6, 3, 7, 8, 4};
    int n = 10;
    for(int i=0; i<n;i++){
        printf("%d ",arr[i]);
    }
    for(int i=0; i<n-1; i++){
        bool flag = false; // Flag to check if any swapping happened
        for(int j=0; j<=n-1-i; j++){
            if(arr[j]<arr[j+1]){  // can be descending or ascending order
                int temp = arr[j];
                arr[j] = arr[j+1];
                arr[j+1] = temp;
                flag = true; // Set flag to true if swapping happened
            

            }
        }
        if(flag == false){ // If no swapping happened, the array is sorted
            break;
        }
    }
    printf("\n");
    for(int i=0; i<n;i++){
        printf("%d ",arr[i]);
    }
    return 0;
}