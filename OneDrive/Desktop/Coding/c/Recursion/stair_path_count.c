#include<stdio.h>
int stair(int n){
    if(n<=2) return n;
    return stair(n-1)+stair(n-2);

}
int main(){
    int n;
    printf("Enter the number :");
    scanf("%d",&n);
    int ans = stair(n);
    printf("%d",ans);
    return 0;
}