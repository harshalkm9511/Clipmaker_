#include <stdio.h>
int fibonacci(int x)
{
    int a = 0;
    int b = 1;
    int sum = 0;
    for (int i = 1; i <= x; i++)
    {
        sum = a + b;
        a = b;
        b = sum;
    }
    return sum;
}
int main()
{
    int n;
    printf("Enter the number :");
    scanf("%d", &n);

    for (int i = 1; i <= n; i++)
    {
        int number = fibonacci(i);
        printf("Fibonacci number of %d is : %d\n", i, number);
    }

    return 0;
}