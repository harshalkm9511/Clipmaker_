#include <stdio.h>
int main()
{
    int r, c;
    printf("Enter raw of matrix :");
    scanf("%d", &r);
    printf("Enter column of matrix :");
    scanf("%d", &c);
    int a[r][c];
    for (int i = 0; i < r; i++)
    {
        for (int j = 0; j < c; j++)
        {
            scanf("%d", &a[i][j]);
        }
    }
    printf("\n");
    int minr = 0;
    int minc = 0;
    int maxr = r - 1;
    int maxc = c - 1;
    int tne = r * c;
    int count = 0;
    int b[r][c];
    while (count < tne)
    {
        for (int j = minc; j <= maxc && count < tne; j++)
        {
            b[minr][j] = a[minr][j];
            count++;
        }
        minr++;
        

        for (int i = minr; i <= maxr && count < tne; i++)
        {
            b[i][maxc] = a[i][maxc];
            count++;
        }
        maxc--;
        

        for (int j = maxc; j >= minc && count < tne; j--)
        {
            b[maxr][j] =  a[maxr][j];
            count++;
        }
        maxr--;
        
        for (int i = maxr; i >= minr && count < tne; i--)
        {
            b[i][minc] = a[i][minc];
            count++;
        }
        minc++;
        
    }
    for(int i=0; i<r; i++){
        for(int j=0; j<c; j++){
            printf("%d",b[i][j]);
        }
        printf("\n");
    }

    return 0;
}