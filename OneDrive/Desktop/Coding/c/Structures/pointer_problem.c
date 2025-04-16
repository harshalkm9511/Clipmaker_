#include<stdio.h>
typedef int* pointer;
int main(){
    int x =5, y = 7;
//  int *a =&x,b=&y;  that is the problem
    int *a =&x,*b=&y; // this is the solution
    pointer a=&x,b=&y; // this is the solution 
    printf("%p\n",a);
    printf("%p\n",b);
    return 0;
}