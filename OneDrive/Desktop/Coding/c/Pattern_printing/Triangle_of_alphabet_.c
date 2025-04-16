#include <stdio.h>
int main()
{
    int n;
    printf("Enter the number :");
    scanf("%d", &n);
    for (int i = 1; i <= n; i++)
    {
        int a = 65;
        for (int j = 1; j <= i; j++)
        {
            char ch = a;
            a++;
            printf("%c ", ch);
        }
        printf("\n");
    }
    return 0;
}