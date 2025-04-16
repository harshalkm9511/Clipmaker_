#include <stdio.h>
int main()                   /* If index is odd then arr is multiply by 2 else if even then add 10 in arr*/
{
    int arr[5];
    for (int i = 0; i <= 4; i++)
    {
        printf("Enter the number :");
        scanf("%d", &arr[i]);
    }
    for (int i = 0; i <= 4; i++)
    {
        printf("%d ", arr[i]);
    }
    printf("\n");
    for (int i = 0; i <= 4; i++)
    {
        if (i % 2 == 0)
        {
            arr[i] += 10;
            printf("Even:%d ", arr[i]);
        }
        else
        {
            arr[i] *= 2;
            printf("odd :%d ", arr[i]);
        }
    }
    return 0;
}