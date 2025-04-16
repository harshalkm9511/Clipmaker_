#include<stdio.h>
int main(){
    // Reading a file
    FILE *ptr = fopen("Harshal.txt","r");
        char str[100];
    while(fgets(str,100,ptr)!=NULL){
        printf("%s",str);
    }

    //creating a file
    FILE* ptr1 = fopen("kishor.txt","w");
    char str1[] = "I am  going to become Top 1% Coder in world";
    fputs(str1,ptr1);
    fclose(ptr1);
    
    return 0;
}