#include <stdio.h>
int factorial(int x)
{
    int fact = 1;
    for (int i = 1; i <= x; i++)
    {
        fact = fact * i;
    }
    return fact;
}

int combination(int n, int r)
{
    int nfact = factorial(n);
    int rfact = factorial(r);
    int nrfact = factorial(n-r);
    int nCr =  nfact/ (rfact *nrfact );
    return nCr;
}

int main()
{
    int n;
    printf("Enter the number :");
    scanf("%d", &n);
    int nsp = n;
    int nst = 0;

    for (int i = 0; i <= n; i++)
    {

        for (int j = 1; j <= nsp; j++)
        {
            printf("  ");
        }
        for (int k = 0; k <= nst; k++)
        {
            int value = combination(i, k);
            printf("%d   ",value);
        }
        nsp--;
        nst++;
        printf("\n");
       
    }
    return 0;

    }

    //OR//

//     #include <stdio.h>

// int factorial(int x)
// {
//     int fact = 1;
//     for (int i = 1; i <= x; i++)
//     {
//         fact = fact * i;
//     }
//     return fact;
// }

// int combination(int n, int r)
// {
//     int nfact;
//     int rfact;
//     int nrfact;
//     int nCr;
//     nfact = factorial(n);
//     rfact = factorial(r);
//     nrfact = factorial(n - r);
//     nCr = nfact / (rfact * nrfact);
//     return nCr;
// }
// int main()
// {
//     int n, r;
//     printf("ENter the number n :");
//     scanf("%d", &n);
//     int nst = 1;
//     int nsp = n;

//     for (int i = 0; i <= n; i++)
//     {
//         for (int j = 1; j <= nsp; j++)
//         {
//             printf("  ");
//         }
//         for (int k = 0; k <= nst - 1; k++)
//         {
//             int value = combination(i, k);
//             printf("%d   ", value);
//         }
//         nsp--;
//         nst++;
//         printf("\n");
//     }
//     return 0;
// }