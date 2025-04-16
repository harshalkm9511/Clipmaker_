#include<stdio.h>
#include<stdlib.h>
int main(){
  /*  int x= 10;
    int* ptr = NULL;
    printf("%p\n",ptr);*/

    int* arr = (int*)calloc(5,sizeof(int));
    int* p = arr;

    free(p);

    arr--;

    return 0;
}