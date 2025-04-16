#include<stdio.h>
int main(){
    float x;
    printf("Enter the point X :");
    scanf("%f",&x);
    float y;
    printf("Enter the point Y :");
    scanf("%f",&y);
    if(x==0 && y!=0){
        printf("The points lies on the y-axix");
    }
    else if(y==0 && x!=0){
        printf("The points lies on the x-axis");
    }
    else if(x!=0 && y!=0){

        printf("The points not lies on center and both axis");
    }
    else{
        printf("the points lies on center");
    }
        
    return 0;
}