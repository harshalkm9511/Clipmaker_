#include<stdio.h>
#include<string.h>
int main(){
  typedef  struct cricketer{
        char name[20];
        int age;
        int tests;
         int testrunsavg;
    } cricketer;
    cricketer arr[3];
   for(int i=0;i<3;i++){
        printf("Enter name of cricketer %d: ",i+1);
        scanf("%s",arr[i].name);
        printf("Enter age of cricketer %d: ",i+1);
        scanf("%d",&arr[i].age);
        printf("Enter number of tests played by cricketer %d: ",i+1);
        scanf("%d",&arr[i].tests);
        printf("Enter test runs average of cricketer %d: ",i+1);
        scanf("%d",&arr[i].testrunsavg);
        printf("\n");
    }
    for(int i=0;i<3;i++){
        printf("Name of cricketer %d: %s\n",i+1,arr[i].name);
        printf("Age of cricketer %d: %d\n",i+1,arr[i].age);
        printf("Number of tests played by cricketer %d: %d\n",i+1,arr[i].tests);
        printf("Test runs average of cricketer %d: %d\n",i+1,arr[i].testrunsavg);
        printf("\n");
    }
    return 0;
}