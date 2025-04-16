#include <stdio.h>
int main()
{
    int n;
    printf("Enter the number :");
    scanf("%d", &n);
    int a = n;
    for (int i = 1; i <= n; i++)
    {
        for (int j = 1; j <= n+1-i; j++) // we can solve this by other method
        {               // j<=a

            printf("#");
        }
       // a--;
        printf("\n");
    }
    return 0;
}