// input and output of strings is same as like arrays
#include<stdio.h>
int main(){
    /* integers take greater memory than strings , integers take 4 bit of memory
    and strings take only one bit of memory */

    // char a[4] = {'a','f','k','l'};  // array of strings
    // printf("Address of char :\n");
    // printf("%p\n",&a[0]);
    // printf("%p\n",&a[1]); // memory address of char is different by 1 bit
    // printf("%p\n",&a[2]);
    // printf("%p\n",&a[3]);

    // int b[4] = {1,2,3,4,};  // // array of char
    // printf("Address of integer :\n");
    // printf("%p\n",&b[1]);  // memory address of integer is different by 4 bit
    // printf("%p\n",&b[0]);
    // printf("%p\n",&b[2]);
    // printf("%p\n",&b[3]);

    // ASCII VALUE OF CHARACTOR ==> A = 65 & a = 97
    // ASCII VALUE OF INTEGER ==> 0 = 48 & 9 = 50 
     
    // type casting 
    // char ch = '9';
    // int a = ch;
    // printf("%d",a);

    // charactor array 
    char arr[11] = {'H','e','l','l','o',' ','W','o','r','l','d'};
    for(int i=0; i<11; i++){
        printf("%c",arr[i]);
    }
    return 0;
}