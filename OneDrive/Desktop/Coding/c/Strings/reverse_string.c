#include <stdio.h>
#include <string.h>
int main()
{
    char str[40];
    printf("Enter the string :");
    // scanf("%[^\n]s",str);
    gets(str);
    puts("Your string is :"); /* PUTS gives automatically \n */
    printf("%s\n", str);

    // To measure the size of array //
    int i = 0;
    int size = 0;
    while (str[i] != '\0')
    {
        size++;
        i++;
    }
    printf("The size of array is %d \n", size);

    // REVERSE STRING / SWAP STRING //
    for (int i = 0, j = size - 1; i < j; i++, j--)
    {
        char temp = str[i];
        str[i] = str[j];
        str[j] = temp;
    }

    puts("The reverse string is :");
    puts(str);

    return 0;
}