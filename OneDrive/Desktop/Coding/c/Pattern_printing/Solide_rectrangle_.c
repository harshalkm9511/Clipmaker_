#include<stdio.h>
int main(){
    int n , m;
    printf("Enter the raw :");
    scanf("%d",&n);
    printf("Enter the culumn :");
    scanf("%d",&m);
    // **********.....upto n no stars
    for(int i=1; i<=n; i++){       //this prints raw
        for(int i=1; i<=m; i++){      //this prints column
            printf("*");
        }
        printf("\n");      //use to print code at next line
    }
    return 0;
}