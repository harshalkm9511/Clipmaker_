#include<stdio.h>
#include<string.h>
int main(){
    char str[40];
    scanf("%s",str);  // --> this function print only first word
    printf("%s",str); // --> this function print only first word

    /* to avoid this condition we can use */
    // scanf("%[^\n]s",str);
    return 0;

}