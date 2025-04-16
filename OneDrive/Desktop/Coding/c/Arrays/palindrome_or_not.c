 #include <stdio.h>
int main()
{
    int n;
    printf("Ente the size of array :");
    scanf("%d", &n);
    int a = n;
    int arr[a];
    for (int i = 0; i <= a - 1; i++)
    {
        printf("enter number :");
        scanf("%d", &arr[i]);
    }
    int i=0;
    int j=n-1;
    int count1 = n/2;
    int count =0;
    for(int i=0,j=n-1; i<j;i++,j--){
        if(arr[i]==arr[j]){
            count++;
       }
    }
    if(count1==count) printf("The given array is palindrome\n");
    else printf("The given array is not palindrome\n");;
   printf("%d %d ",count1,count);
   
    return 0;
}
