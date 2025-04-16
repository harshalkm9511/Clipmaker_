#include<stdio.h>
int main(){
    int r ,c ;
    printf("Enter raw :");
    scanf("%d",&r);
    printf("Enter column :");
    scanf("%d",&c);
    int arr[r][c];
    for(int i=0; i<r; i++){
        for(int j=0; j<c; j++){
            scanf("%d",&arr[i][j]);
        }
    }
    printf("Matrix as it is :\n");
    for(int i=0; i<r; i++){
        for(int j=0; j<c; j++){
            printf("%d ",arr[i][j]);
        }
        printf("\n");
    }
    int brr[c][r];
    //  Storing the matrix
    for(int i=0; i<c; i++){
        for(int j=0; j<r; j++){
           brr[i][j] =   arr[j][i]  ;
        }
        
    }
    for(int i=0; i<c; i++){
        for(int j=0; j<r; j++){
            printf("%d ",brr[i][j]);
        }
        printf("\n");
    }
    
    return 0;

}