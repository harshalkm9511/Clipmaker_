#include<stdio.h>
void reverse(int arr[],int a, int b){
    for(int i=a,j=b; i<j; i++,j--){
        int temp = arr[i];
        arr[i] = arr[j];
        arr[j] = temp;
    }
}
int main(){
    int n;
    printf("Enter size of array :");
    scanf("%d",&n);
    int arr[n];
    for(int i=0; i<=n-1;i++){
        printf("Enter number :");
        scanf("%d",&arr[i]);

    }
    int k;
    printf("Enter number of rotation :");
    scanf("%d",&k);
    
    /*STEPS OF ROTATION */
    k = k%n;
    reverse(arr,0,n-1);
    reverse(arr,0,k-1);
    reverse(arr,k,n-1);
    
    for(int i=0; i<=n-1; i++){
        printf("%d ",arr[i]);
    }
    return 0;

}