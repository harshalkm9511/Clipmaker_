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
            if (i != j)
            {
                if (arr[i] + arr[j] == x)
                    pairs++;
            }
            else
            {
                continue;
            }
        }
    }
    printf("Total pairs : %d", pairs);
    return 0;
}