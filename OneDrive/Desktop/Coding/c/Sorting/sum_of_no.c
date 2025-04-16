#include <stdio.h>
int main()
{

    int arr[5] = {5, 5, 3, 1, 2};
    int n = 5;

    for (int i = 0; i <= n - 1; i++)
    {
        int j = i;
        while (j >= 1 && arr[j] < arr[j - 1])
        {
            int temp = arr[j];
            arr[j] = arr[j - 1];
            arr[j - 1] = temp;
            j--;
        }
    }

    // preparing number 1
    int num1 = 0;
    for (int i = 0; i < n; i++)
    {
        num1 = num1 * 10 + arr[i];
    }
    printf("%d\n", num1);

    // preforming swap to get the next  number
    for (int i = n - 1; i >= 1; i--)
    {
        if (arr[i] == arr[i - 1])
        {
            continue;
        }
        else
        {
            int temp = arr[i];
            arr[i] = arr[i - 1];
            arr[i - 1] = temp;
            break;
        }
    }

    // preparing number 2
    int num2 = 0;
    for (int i = 0; i < n; i++)
    {
        num2 = num2 * 10 + arr[i];
    }

    printf("%d\n", num2);
    printf("The difference between %d and %d  is %d\n", num1, num2, num2 - num1);
    return 0;
}