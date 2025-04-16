#include <stdio.h>

int main()
{
    int arr[5][5] = {{1, 1, 1, 1, 1}, {0, 0, 1, 0, 1}, {0, 0, 0, 0, 1}, {1, 1, 0, 0, 0}, {0, 1, 1, 1, 1}};
  
    int count[5];
    for (int i = 0; i < 5; i++)
    {
        count[i] = 0;
        for (int j = 0; j < 5; j++)
        {
            if(arr[i][j]==1){
            count[i]++;
            }
        }
    }
    
int maxcount=0 ,raw;
    for( int i=0; i<5;i++){
        if(maxcount<count[i]){
        maxcount=count[i];
        raw=i+1;}
    
}
printf("raw : %d , No. of 1 : %d times", raw,maxcount);
    return 0;
}