#include <stdio.h>
int main()
{
    int n;
    printf("Enter the number :");
    scanf("%d", &n);
    int nst = n;
    int nsp = 1;
    int nst1 = n;
    int h = 65;
    for (int m = 1; m <= 2 * n + 1; m++)
    {
        printf("%c ", h);
        h++;
    }
    printf("\n");
    for (int i = 1; i <= n; i++)
    {
        int a = 65;
        for (int j = 1; j <= nst; j++)
        {
            char ch = a;
            printf("%c ", a);
            a++;
        }
        for (int k = 1; k <= nsp; k++)
        {
            printf("  ");
            a++;
        }
        for (int l = 1; l <= nst1; l++)
        {
            printf("%c ", a);
            a++;
        }
        printf("\n");
        nst--;
        nsp += 2;
        nst1--;
    }
    return 0;
}