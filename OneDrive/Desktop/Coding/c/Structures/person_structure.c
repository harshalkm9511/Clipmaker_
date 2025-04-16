#include<stdio.h>
int main(){
    struct person{
        char name[20];
        int age;
        float salary;
    };
    struct person p1;
   strcpy(p1.name,"Harshal");
    p1.age = 24;
    p1.salary = 100000.0;

    struct person p2;
    strcpy(p2.name,"rajveer");
    p2.age = 25;
    p2.salary = 200000.0;


    return 0;

}