#include<stdio.h>
#include<string.h>
int main(){

    /* FUNCTIONS OF STRING */

    char s1[] = " microsoft";
    int x= strlen(s1); //===> that function returns the length of string.
    printf("length :%d\n",x);

    char s2[15];
    strcpy(s2,s1);//===> That function use to copy from s2 to s1.
    printf("%s\n",s2); 

    char s3[20] = "Hello";
    strcat(s3,s1); //=====> That function use to add two strings & poiter will not work.
    printf("%s\n",s3);

    strcmp(s1,s2); // ===> that function is use to compare two strings & results in boolian.

// strncpy(s1,s2); //===> copy subscripting of size len starting from s1 charactor pointer into s2.

    return 0;
}