#include <stdio.h>
int main()
{
    int n;
    printf("ENter the number :");
    scanf("%d", &n);
    for (int i = 1; i <= n; i++)
    {
        for (int j = 1; j <= n + 1 - i; j++)
        {
            printf("  ");
        }
        for (int k = 1; k <= n; k++)     // k<=i
        {
            printf("* ");
        }
        // for (int l = 1; l <= n + 1 - i; l++)
        // {
        //     printf("* ");
        // }

        printf("\n");
    }
    return 0;
}