#include <stdio.h>
#include <string.h>
void printperson(person p){
    printf("Name: %s\n", p.name);
    printf("Age: %d\n", p.age);
    printf("Salary: %.2f\n", p.salary);
}
int main()
{
    typedef struct person
    {
        char name[20];
        int age;
        float salary;
    } person;

    person p1;
    strcpy(p1.name, "Harshal");
    p1.age = 24;
    p1.salary = 100000.0;

    person p2;
    strcpy(p2.name, "rajveer");
    p2.age = 25;
    p2.salary = 200000.0;

    

    return 0;
}