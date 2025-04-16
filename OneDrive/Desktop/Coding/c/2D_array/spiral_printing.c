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
    while (count < tne)
    {
        for (int j = minc; j <= maxc && count < tne; j++)
        {
            printf("%d ", a[minr][j]);
            count++;
        }
        minr++;
        printf("\n");

        for (int i = minr; i <= maxr && count < tne; i++)
        {
            printf("%d ", a[i][maxc]);
            count++;
        }
        maxc--;
        printf("\n");

        for (int j = maxc; j >= minc && count < tne; j--)
        {
            printf("%d ", a[maxr][j]);
            count++;
        }
        maxr--;
        printf("\n");
        for (int i = maxr; i >= minr && count < tne; i--)
        {
            printf("%d ", a[i][minc]);
            count++;
        }
        minc++;
        printf("\n");
    }

    return 0;
}