#include<stdio.h>
int main(){
    /* char ch = '\0';
    int a = ch;         //ascii value of null charactor (\0) is 0;
    printf("%d",a); 
    */
  /* int x =0;
   char ch = x;
   printf("%c",ch);
   */

//    we can use \0 for checking condition for string
char ch[] = {'h','e','l','l','o','\0'};
/* int i=0;
while(ch[i]!='\0'){
    printf("%c",ch[i]);
    i++;

}
    */

    // INITIALISATION WITHOUT INDIVIDUAL CHARACHTOR //
   /* char arr[] = "hello_friends\0";
    int j=0; 
    while(arr[j] != '\0'){
        printf("%c",arr[j]);
        j++;
    } */
    // INITIALISATION WITHOUT INDIVIDUAL CHARACHTOR //
    char arr[] = "hello_friends"; // that type of installation already add \0 at end if this use
    int j=0; 
    /* while(arr[j] != '\0'){
        printf("%c",arr[j]);
        j++;
    }
        */

    char x[] = "hello";          /* WAYS OF PRINTING PARTICULAR ELEMENT IN 
                                     arr[i] , *(arr+i) , *(i+arr) , i[arr] */
    x[0] = 98;
    int k=0; 
    while(x[k]!='\0'){
        printf("%c",x[k]);
        k++;
    }
    return 0;
}