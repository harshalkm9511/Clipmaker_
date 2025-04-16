#include<stdio.h>
#include<string.h>
#include<stdbool.h>
int main(){
    typedef struct date {
        int day;
        int month;
        int year;
    }date;
    date d1, d2;
    d1.day = 15;
    d1.month = 9;
    d1.year = 1984;

    d2.day = 15;
    d2.month = 9;
    d2.year = 1984;

    bool flag = true;
    if(d1.day != d2.day || d1.month != d2.month || d1.year != d2.year){
        flag = false;
    }
    if(flag == true){
        printf("Both dates are same\n");
    }else{
        printf("Both dates are different\n");
    }

    return 0;
}