#include<stdio.h>
int main(){
    int arr[10] = {5, 0, 9, 1, 0, 6, 3, 0, 8, 4};
    int n = 10;
    int index = 0;
    for(int i=0;i<n; i++){
        if(arr[i]!= 0){
            arr[index] = arr[i];
            index++;
        }
    }
    while(index <n){
        arr[index] =0;
        index++;
    }
    
    printf("\n");
    for(int i=0; i<n; i++){
        printf("%d ", arr[i]);
    }
    return 0;
}