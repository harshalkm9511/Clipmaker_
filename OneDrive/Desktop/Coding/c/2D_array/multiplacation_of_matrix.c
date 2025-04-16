#include<stdio.h>
int main(){
    int r,c;
    printf("Enter raw of first matrix :");
    scanf("%d",&r);
    printf("Enter column of first matrix :");
    scanf("%d",&c);
    int a[r][c];
    for(int i=0; i<r; i++){
        for(int j=0; j<c; j++){
            scanf("%d",&a[i][j]);
        }
    }
    int m,n;
    printf("Enter raw of second matrix :");
    scanf("%d",&m);
    printf("Enter the second column of matrix :");
    scanf("%d",&n);
    int b[m][n];
    for(int i=0; i<m;i++){
        for(int j=0; j<n; j++){
            scanf("%d",&b[i][j]);
        }

    }
    //check
    if(c!=m) {
        printf(" Matrix cannot be multipliyed ");
    }
    else{
        int res[r][n];
        //multiplying
        for(int i=0; i<r; i++){
            
            for(int j=0; j<n; j++){
                res[i][j] =0;
                for(int k=0; k<c; k++){
                    res[i][j] += a[i][k] *b[k][j];
                }
            }
        }
        for(int i=0; i<r; i++){
            for(int j=0; j<n; j++){
                printf("%d ",res[i][j]);
            }
            printf("\n");
        }

    }
    return 0;
}


// #include <stdio.h>
// int main()
// {
//     int r, c;

//     printf("enter raw of first matrix :");
//     scanf("%d", &r);
//     printf("Enter column of first matrix :");
//     scanf("%d", &c);

//     int a[r][c]; //= {{1,2},{3,4},{5,6}};
//     for (int i = 0; i < r; i++)
//     {
//         for (int j = 0; j < c; j++)
//         {
//             scanf("%d", &a[i][j]);
//         }
//     }

//     int m, n;
//     printf("enter raw of second matrix :");
//     scanf("%d", &m);
//     printf("Enter column of second matrix :");
//     scanf("%d", &n);

//     int b[m][n]; //= {{1,2,3,4},{5,6,7,8}};
//     for (int i = 0; i < m; i++)
//     {
//         for (int j = 0; j < n; j++)
//         {
//             scanf("%d", &b[i][j]);
//         }
//     }

//     // check
//     if (c != m)
//     {
//         printf("The matrix cannot be multiply ");
//     }

//     int res[r][n];

//     // multipliying
//     for (int i = 0; i < r; i++)
//     {
//         for (int j = 0; j < n; j++)
//         {
//             // i raw of a[][] and j column of b[][]
//             // (a[i][0], a[i][1] , a[i][2]) * (b[0][j] , b[1][j] , b[2][j])
//             res[i][j] = 0;
//             for (int k = 0; k < c; k++)
//             {
//                 res[i][j] += a[i][k] * b[k][j];
//             }
//         }
//     }
//     for (int i = 0; i < r; i++)
//     {
//         for (int j = 0; j < n; j++)
//         {
//             printf("%d ", res[i][j]);
//         }
//         printf("\n");
//     }
//     return 0;
// }