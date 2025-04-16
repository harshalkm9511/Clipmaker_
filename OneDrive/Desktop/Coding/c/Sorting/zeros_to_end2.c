#include<stdio.h>
 
int main(){
    int arr[10] = {5, 0, 9, 0, 5, 0, 3, 7, 8, 4};
    int n = 10;
    for(int i=0; i<n;i++){
        printf("%d ",arr[i]);
    }
    for(int i=0; i<n-1; i++){
        
        for(int j=0; j<=n-1-i; j++){
            if(arr[j]==0){  // can be descending or ascending order
                int temp = arr[j];
                arr[j] = arr[j+1];
                arr[j+1] = temp;
                
            

            }
        
       
        }
    }
    printf("\n");
    for(int i=0; i<n;i++){
        printf("%d ",arr[i]);
    }
    return 0;
}