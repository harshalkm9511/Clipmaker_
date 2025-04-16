#include <stdio.h>
int factorial(int x)
{
    int product = 1;
    for (int i = 1; i <= x; i++)
    {
        product = product * i;
    }
    return product;
}
int main()
{
    int n;
    printf("Enter the number :");
    scanf("%d", &n);
    for (int i = 1; i <= n; i++)
    {
        int fact = factorial(i);
        printf("The factorial of %d is : %d  ", i, fact);
        printf("\n");
    }
    return 0;
}