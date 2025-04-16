#include<stdio.h>
int main(){

    float x1;
    printf("Enter the coordinates x1 :");
    scanf("%f:",&x1);
    float y1;
     printf("Enter the coordinates y1 :");
    scanf(" %f:",&y1 );
    float x2;
     printf("Enter the coordinates x2 :");
    scanf(" %f:",&x2 );
    float y2;
    printf("Enter the coordinates y2 :");
    scanf(" %f:",&y2 );
    float x3;
    printf("Enter the coordinates x3 :");
    scanf(" %f:",&x3 );
    float y3;
    printf("Enter the coordinates y3 :");
    scanf(" %f:",&y3 );
    float m1;
    m1 = (y2-y1)/(x2-x1);
    float m2 ;
    m2 = (y3-y2)/(x3-x2);
    if(m1==m2){
        printf("The points lies on a straight line");
    }
    else{printf("The points do not lies on a straight line");
    }
    return 0;
}