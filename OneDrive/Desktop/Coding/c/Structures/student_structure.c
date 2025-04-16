#include<stdio.h>
#include<string.h>

typedef struct student{
    int rollno;
    char name[20];
    char branch[20];
    char course[20];
    int year;
}student;

void compare(student s1,student s2){
    if(strcmp(s1.branch,s2.branch)==0){
        printf("the dipartments are same");
    }
    else {
         printf("The dipartments are not same");
    }
}

int main(){
    student s1, s2;
    s1.rollno = 33;
    strcpy(s1.name, "Harshal");
    strcpy(s1.branch, "CSE");
    strcpy(s1.course, "Btech");
    s1.year = 2024;

    s2.rollno = 34;
    strcpy(s2.name, "Shubham");
    strcpy(s2.branch, "CSE");
    strcpy(s2.course, "Btech");
    s2.year = 2024;

    compare(s1,s2);

    return 0;
}