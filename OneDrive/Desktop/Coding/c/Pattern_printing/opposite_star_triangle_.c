#include <stdio.h>
int main()
{
    int n;
    printf("Enter the number");
    scanf("%d", &n);
    int a = 0;
    for (int i = 1; i <= n; i++)
    {
        for (int j = 1; j <= n; j++)
        {
            a = i + j;
            if (a >= n + 1)
            {

                printf("* ");
            }
            else
                printf("  ");
        }
        printf("\n");
    }
    return 0;
}
