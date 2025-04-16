#include <stdio.h>
int main()
{
    int n;
    printf("Enter the number :");
    scanf("%d", &n);
    for (int i = 1; i <= n; i++)
    { // i prints the raw
        for (int j = 1; j <= n; j++)
        { // j prints the column
            if (i == 1 || i == n || j == 1 || j == n)
            {
                printf("# ");
            }
            else
            {
                printf("  ");
            }
        }
        printf("\n");
    }

    return 0;
}