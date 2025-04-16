#include<stdio.h>
int main(){
    // THIS IS DUPLICATE NUMBER DETECTION USING SUM AND SQUARE SUM METHOD

    int arr[10] = {1,2,3,4,5,6,7,9,9,10}; // Array with a duplicate
    int n = 10; // Total numbers in the array

    int expected_sum = (n * (n + 1)) / 2; // Sum of first n natural numbers
    int expected_square_sum = (n * (n + 1) * (2 * n + 1)) / 6; // Sum of squares of first n natural numbers

    int actual_sum = 0, actual_square_sum = 0;

    for(int i = 0; i < n; i++){
        actual_sum += arr[i];
        actual_square_sum += arr[i] * arr[i];
    }

    int sum_diff = actual_sum - expected_sum; // Difference between actual and expected sum
    int square_sum_diff = actual_square_sum - expected_square_sum; // Difference between actual and expected square sum

    int duplicate = (sum_diff + square_sum_diff / sum_diff) / 2; // Formula to find duplicate
    printf("%d is the duplicate number\n", duplicate);

    return 0;
}