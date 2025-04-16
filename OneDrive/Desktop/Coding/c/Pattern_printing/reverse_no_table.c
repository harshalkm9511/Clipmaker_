#include <stdio.h>
int main()
{
    int n;
    printf("Enter the number :");
    scanf("%d", &n);
    int nst = n;
    int nsp = 1;
    int nst1 = n;
    int o = n;
    int y = 1;
    int z = 2 * n + 1;
    for (int x = 1; x <= z; x++)
    {
        printf("%d ", y);
        if (x < z / 2 + 1)
        {
            y++;
        }
        else
        {
            y--;
        }
    }
    printf("\n");

    for (int i = 1; i <= n; i++)
    {
        int h = o;
        int a = 1;
        for (int j = 1; j <= nst; j++)
        {
            printf("%d ", a);
            a++;
        }
        for (int k = 1; k <= nsp; k++)
        {
            printf("  ");
        }

        for (int l = 1; l <= nst1; l++)
        {
            printf("%d ", h);
            h--;
        }
        printf("\n");

        nst--;
        nsp += 2;
        nst1--;
        o--;
    }
    return 0;
}