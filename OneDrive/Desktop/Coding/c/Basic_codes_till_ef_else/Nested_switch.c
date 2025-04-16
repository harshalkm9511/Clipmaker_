#include <stdio.h>
int main()
{
    int marks, age;
    printf("Enter the marks :");
    scanf("%d", &marks);
    printf("Enter the age :");
    scanf("%d", &age);

    switch (age)
    {
    case 18:
        printf("The age is 18\n");
        switch (marks)
        {
        case 45:
            printf("The marks is 45");
            break;
        case 70:
            printf("The marks is 70");
            break;
        case 90:
            printf("The marks is 90");
            break;
        default:
            printf("nothing match");
        }
        break;
    case 17:
        printf("The age is 17\n");
        switch (marks)
        {
        case 45:
            printf("The marks is 45");
            break;
        case 70:
            printf("The marks is 70");
            break;
        case 90:
            printf("The marks is 90");
            break;
        default:
            printf("nothing match");
        }
        break;
    case 16:
        printf("The age is 16\n");
        switch (marks)
        {
        case 45:
            printf("The marks is 45");
            break;
        case 70:
            printf("The marks is 70");
            break;
        case 90:
            printf("The marks is 90");
            break;
        default:
            printf("nothing match");
        }
        break;
    default:
        printf("THe marks and age are not valid");
    }
    return 0;
}