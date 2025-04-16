#include<stdio.h>
int main(){
    int a=5;
    int* x = &a;     //===> store the address of a in x
     //printf("%p\n",x);    print address of a which store in x
    //printf("%p",&x);      print the address of x
    
    *x =7;  //-----> automatically change the value of a 
    printf("%d",a);                     //    which's address store in x
    
    return 0;
}