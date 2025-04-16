#include<stdio.h>
int main(){
    int x=4,y,z;
    y= --x;
    z= x--;
    printf("%d %d %d",x,y,z);
    return 0; //output= x=2 ,y=3 ,, z=3

}