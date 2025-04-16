#include<stdio.h>
#include<stdlib.h>
int main(){
    int n;
    printf("Enter the size :");
    scanf("%d",&n);

    int *arr = (int*)malloc(n*sizeof(int));
    int * p= arr;
    for(int i=1; i<=n; i++){
        scanf("%d",&(*arr));
        arr++;
    }
    for(int i=1; i<=n; i++){
        printf("%d ",(*p));
        p++;
    }
    return 0;
}