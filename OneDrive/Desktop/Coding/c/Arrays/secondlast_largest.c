/*#include<stdio.h>
#include<limits.h>
int main(){
    int arr[5];
    for(int i=0; i<=4; i++){
        printf("Enter the %d number :",i+1);
        scanf("%d",&arr[i]);
    }
    int max = INT_MIN;    //Use for maxinum
    int smax = INT_MIN;     //  use for secondlast max
    for(int i=0;i<=4; i++){
        if(max < arr[i]) max = arr[i];
  }
  for(int i=0;i<=4; i++){
    if(max != arr[i] && smax < arr[i]) smax = arr[i];
}

    printf(" second largest number is %d",smax);
    return 0;
}*/

/* BY ONE LOOP */

#include<stdio.h>
#include<limits.h>
int main(){
    int n;
    printf("Enter the size :");
    scanf("%d",&n);
    int arr[n];
    int max = INT_MIN;
    int smax = INT_MIN;
    for(int i=0; i<=n-1; i++){
        printf("Enter number :");
        scanf("%d",&arr[i]);
    }
    for(int i=0; i<=n-1; i++){
        if(max < arr[i]){
            smax = max;
             max = arr[i];
            }
            else if(smax<arr[i] && max != arr[i]){
                smax = arr[i];
            }
    }
    printf("%d",smax);
    return 0;
}
