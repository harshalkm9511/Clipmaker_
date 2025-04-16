#include <stdio.h>
#include <limits.h>
int main()
{
    int arr[10] = {5, 2, 9, 1, 5, 6, 3, 7, 8, 4};
    int n = 10;
    int k = 10; // kth smallest element to find
    for (int i = 0; i < n; i++)
    {
        printf( "%d ", arr[i]);
    }
    for (int i = 0; i < n - 1; i++)
    {
        int min = INT_MAX;
        int index = -1;
        for (int j = i; j < n; j++)
        {
            if (min > arr[j])
            {
                min = arr[j];
                index = j;
            }
        }
        int temp = arr[index];
        arr[index] = arr[i]; 
        arr[i] = temp;
    }
    for(int i=0; i<k; i++){
        if(i==k-1){
            printf("\n %d is the %dth smallest element\n", arr[i], k);
        }
       

    }
    
   
        
    
    return 0;
}