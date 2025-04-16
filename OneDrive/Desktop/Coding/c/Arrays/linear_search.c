#include<stdio.h>
#include<stdbool.h>
int main(){
    int arr[7] = {1,2,3,4,5,6,7};
    int x=8;
    bool cnd = false;
    int chk = 0;
    for(int i=0; i<=6; i++){
        if(arr[i]==x){
            cnd = true;
            chk = i;
            break;
        }
    }
    if(cnd == false) printf("%d is not present in array",x);
    else printf("%d is present in array at index %d",x,chk);
    return 0;
}