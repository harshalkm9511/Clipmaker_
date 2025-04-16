#include <stdio.h>
int factorial(int a)
{
    int fact = 1;
    for (int i = 2; i <= a; i++)
    {
        fact = fact * i;
    }
    return fact;
}
int main()
{
    int n, r;
    printf("Enter the value of n :");
    scanf("%d", &n);
    printf("Enter the value of r :");
    scanf("%d", &r);
    int nfac = factorial(n);
    int rfac = factorial(r);
    int nrfac = factorial(n - r);
    int nCr = nfac / (rfac * nrfac);   //or  for  nPr= nfac/(n-r)fac
    printf("The value of combination is : %d\n", nCr);
    return 0;
}
