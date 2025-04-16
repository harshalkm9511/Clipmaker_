#include <stdio.h>
int main()
{
    int n;
    printf("Ente the size of array :");
    scanf("%d", &n);
    int a = n;
    int arr[a];
    for (int i = 0; i <= a - 1; i++)
    {
        printf("enter number :");
        scanf("%d", &arr[i]);
    }
    int x;
    printf("Enter value :");
    scanf("%d", &x);
    int pairs = 0;
    for (int i = 0; i <= a - 1; i++)
    {
        for (int j = i; j <= a - 1; j++)
        {
            for (int k = j; k <= a - 1; k++)
            {
                if (i != j && j != k)
                {
                    if (arr[i] + arr[j] + arr[k] == x)
                    {
                        pairs++;
                        printf("(%d,%d,%d)", arr[i], arr[j], arr[k]);
                    }
                }
                else
                    continue;
            }
        }
    }
    printf("\n");
    printf("Total pairs : %d", pairs);
    return 0;
}