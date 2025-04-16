#include<stdio.h>
int main(){
    int target = 20;
    int arr[10] = {1,2,3,4,5,6,7,8,9,10};
    int i = 0;
    int j = 9;

    while(i < j) { // Loop until the pointers cross
        if(arr[i] + arr[j] == target) {
            printf("Found the pair (%d, %d)\n", arr[i], arr[j]);
            return 0; // Exit after finding the pair
        } 
        else if(arr[i] + arr[j] > target) {
            j--; // Move the right pointer left
        } 
        else {
            i++; // Move the left pointer right
        }
    }

    printf("No pair found\n"); // If no pair is found
    return 0;
}