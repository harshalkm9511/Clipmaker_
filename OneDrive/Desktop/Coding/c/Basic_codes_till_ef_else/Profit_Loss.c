#include<stdio.h>
int main(){
    int cp,sp;
    printf("Enter the Cost price :");
    scanf("%d",&cp);

    printf("Enter the Selling price :");
    scanf("%d",&sp);
    
    if(sp>cp){
        printf("PROFIT");
    }
    else if(sp<cp){
        printf("LOSS");
    }
    else{
        printf("NO PROFIT AND NO LOSS");

    }

    return 0;
}