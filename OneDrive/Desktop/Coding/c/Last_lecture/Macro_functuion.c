#include<stdio.h>
#define pi 3.14159265359

//without making 3 line function we can make it in one line
#define area(r) (pi*r*r)

// float area(float r){
//     return pi*r*r;
// }

int main(){

// printf("%.10f\n", pi);

printf("%f\n",area(10));
 
    return 0;
}