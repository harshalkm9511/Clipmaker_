#include<stdio.h>
#include<stdlib.h>
int main(){
    int *ptr = (int*)malloc(10*4);
    printf("%p\n",ptr);
    ptr = realloc(ptr,11*4);
    printf("%p\n",ptr);

    // After reallocation the address is different therefore 
    // the address is changed and the old address is freed
    return 0;
}