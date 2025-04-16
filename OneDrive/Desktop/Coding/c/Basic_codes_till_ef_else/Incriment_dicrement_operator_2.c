#include<stdio.h>
int main(){
    int x=4 , y= 3, z;
    z=x-- -y; //4-3=1,and x=4-1=3
    printf("%d %d %d ",x,y,z);
    return 0;
}