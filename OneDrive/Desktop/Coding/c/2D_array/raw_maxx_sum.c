#include <stdio.h>

int main()
{
    int arr[5][5] = {{1, 2, 3, 2, 1}, {4, 5, 6, 3, 5}, {7, 8, 0, 0, 7}, {1, 2, 3, 4, 5}, {50, 4, 3, 2, 1}};
  
    int brr[5];
    for (int i = 0; i < 5; i++)
    {
        brr[i] = 0;
        for (int j = 0; j < 5; j++)
        {
            brr[i] += arr[i][j];
        }
    }
    
int x=0 ,y;
    for( int k=0; k<5;k++){
        if(x<brr[k]){
        x=brr[k];
        y=k+1;}
    
}
printf("raw : %d sum : %d", y,x);
    return 0;
}