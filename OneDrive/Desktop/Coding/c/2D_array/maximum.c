// #include<stdio.h>
// #include<limits.h>
// int main(){
//     int arr[3][3] = {{1,2,3},{4,5,6},{7,8,9}};
//     int max = INT_MIN;
//     for(int i=0; i<3;i++){
//         for(int j=0; j<3;j++){
//             if(max<arr[i][j]){
//                 max = arr[i][j];
//             }
//         } 
 
//     }
//     printf("%d",max);
//     return 0;
// }
  
/* sum of specific matrix */
#include<stdio.h>
#include<limits.h>
int main(){
    int arr[5][5] = {{1,2,3,2,1},{4,5,6,3,5},{7,8,9,8,7},{1,2,3,4,5},{5,4,3,2,1}};
    int sum =0;
    for(int i=1; i<3;i++){
        for(int j=1; j<3;j++){
           sum += arr[i][j]; 
            
        } 
 
    }
    printf("%d",sum);
    return 0;
}