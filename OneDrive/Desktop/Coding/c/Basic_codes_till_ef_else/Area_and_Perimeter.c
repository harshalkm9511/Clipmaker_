#include<stdio.h>
int main(){
    int l,b;
    printf("Enter the length :");
    scanf("%d",&l);
    printf("Enter the breadth :");
    scanf("%d",&b);
    int perimeter = 2*(l+b);
    int area = l*b;
    if(area>perimeter) printf("area is greater than perimeter ");
    
    else if (perimeter > area) printf("Perimeter is greater than area");
    
    else printf(" Both are same ");
    
    return 0;
}
