#include<stdio.h>
int main(){
    int n ;
    printf("Enter the raw :");
    scanf("%d",&n);
    
    // **********.....upto n no stars
    for(int i=1; i<=n; i++){       //this prints raw
        for(int j =1; j <=n; j++){      //this prints column
            printf("@ ");
        }
        printf("\n");      //use to print code at next line
    }
    return 0;
}