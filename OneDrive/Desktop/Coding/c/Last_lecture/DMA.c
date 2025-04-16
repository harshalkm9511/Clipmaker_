#include<stdio.h>
#include<stdbool.h>
#include<stdlib.h>
int main(){
    int n;
   /* printf("Enter the size :");
    scanf("%d",&n);*/

    /* int arr[n];*/

  /*  Dynamic Memory Allocation
   int* arr = new int[n]; */

   /* for(int i=0; i<n; i++){
        scanf("%d",&arr[i]);
    }*/

   /* for(int i=0; i<n; i++){
        printf("%d ",arr[i]);
    }*/

    /* Printing Size of data type 
    int a= sizeof(int);
    int b= sizeof(float);
    int c= sizeof(bool);
    int d= sizeof(char);
    printf("%d %d %d %d\n",a,b,c,d);*/

    //Declaring size of array using malloc
   int * arr = (int*)malloc(5*sizeof(int));

   //Declaring size of array using calloc
   char *brr = (char*)calloc(5,sizeof(char));

   printf("%d\n",*arr);

    printf("%d",*brr);
    return 0;
} 