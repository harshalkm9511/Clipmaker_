#include<stdio.h>
#include<string.h>
typedef struct person{
    int age;
    float waight;
}person;

int main(){
 
    person harshal;
    //harshal.age = 18;
    //harshal.waight =61.55;
    person *x = &harshal;
    (*x).age =18;
    (*x).waight = 61.55;
    printf("%d\n",harshal.age);
    printf("%f\n",harshal.waight);
    return 0;
}