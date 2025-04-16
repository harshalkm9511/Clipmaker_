#include<stdio.h>
int main(){
    int r,c;
    printf("Enter raw of matrix :");
    scanf("%d",&r);
    printf("Enter column of matrix :");
    scanf("%d",&c);
    int arr[r][c];
    for(int i=0; i<r; i++){
        for(int j=0; j<c; j++){
            scanf("%d",&arr[i][j]);

        } 
    }
    for(int j=0; j<c; j++){
        if(j%2==0){
            for(int i=r-1;i>=0; i--){
                printf("%d ",arr[i][j]);
            }

        }
        else{
            for(int i=0; i<r; i++){
                printf("%d ",arr[i][j]);
            }
        }
        printf("\n");
    }
    return 0;

}

// #include<stdio.h>
// int main(){
//     int r,c;
//     printf("Enter the raw of matrix :");
//     scanf("%d",&r);
//     printf("Enter the column of matrix :");
//     scanf("%d",&c);
//     int arr[r][c];
//     for(int i=0; i<r; i++){
//         for(int j=0; j<c; j++){
//             scanf("%d",&arr[i][j]);
//         }
//     }
//     for(int i=0; i<r; i++){
//         if(i%2==0){
//             for(int j=0; j<c; j++){
//                 printf("%d ",arr[j][i]);
//             }
//         }
//         else{
//             for(int j=c-1; j>=0; j--){
//                 printf("%d ",arr[j][i]);
//             }
//         }
//         printf("\n");
//     }
//     return 0;
// }
