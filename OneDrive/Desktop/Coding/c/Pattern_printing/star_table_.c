#include <stdio.h>
int main()
{
    int n;
    printf("enter the number :");
    scanf("%d", &n);
    int nst = n;
    int nsp = 1;
    int nst2 = n;
    for (int m = 1; m <= 2 * n + 1; m++)
    {
        printf("0 ");
    }
    printf("\n");
    for (int i = 1; i <= n; i++)
    {

        for (int l = 1; l <= nst; l++)
        {
            printf("0 ");
        }
        for (int j = 1; j <= nsp; j++)
        {
            printf("  ");
        }
        for (int k = 1; k <= nst2; k++)
        {
            printf("0 ");
        }
        nst--;
        nsp += 2;
        nst2--;
        printf("\n");
    }
    return 0;
}