#include <stdio.h>
int main()
{
    // int arr[5] = {2,4,6,8,1};
    // arr[3] = 100;      // {2,4,6,100,1} we can change value of variable by this
    // printf("%d",arr[3]); // we can't write negative or greater limit of variable

    // float arr[3] = {1.3,4.5,3.2};
    // printf("%f",arr[0]);  

    // char arr[4] = {'A','B','C','D'};
    // printf("%c",arr[1]);

    // int arr[3];
    // arr[0] = 4;
    // arr[1] = 2;
    // arr[2] = 7;
    // printf("%d",arr[0]);

    // INPUT FROM USER :

    /* int arr[3];
     printf("Enter the first element : ");
     scanf("%d",&arr[0]);
     printf("Enter the second element :");
     scanf("%d",&arr[1]);
     printf("enter the third element :");
     scanf("%d",&arr[2]);

     printf("The first element :%d\n",arr[0]);
     printf("The second element :%d\n",arr[1]);
     printf("The third element :%d\n",arr[2]);  */

    // INPUT AND OUTPUT WITH LOOP AND ARRAYS ;

    int arr[4];
    for (int i = 0; i <= 3; i++)
    {
        printf("\nEnter the element no. of %d :", i + 1); /*Input loop*/
        scanf("%d", &arr[i]);
    }
    for (int i = 0; i <= 3; i++)
    {
        printf("The %d no. is : %d\n", i + 1, arr[i]); /*output loop*/  //  WE CAN ALSO WRITE LIKE printf("%d",i[arr]);
    }

    return 0;
}