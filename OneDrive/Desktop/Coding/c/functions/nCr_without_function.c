#include <stdio.h>
int main()
{
    int n, r;
    printf("Enter the value of n :");
    scanf("%d", &n);
    printf("Enter the value of r :");
    scanf("%d", &r);
    int nfac = 1, rfac = 1, nrfac = 1;
    for (int i = 1; i <= n; i++)
    {
        nfac *= i;
    }
    for (int i = 1; i <= r; i++)
    {
        rfac *= i;
    }
    for (int i = 1; i <= (n - r); i++)
    {
        nrfac *= i;
    }
    int nCr = nfac / (rfac * nrfac);
    printf("The combination of given number is : %d", nCr);
    return 0;
}