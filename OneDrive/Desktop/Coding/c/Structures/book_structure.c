#include<stdio.h>
#include<string.h>
int main(){
    struct books{
        char name[50];
        float prise;
        int pages;
    };

    struct books book;
    // printf("Enter book name :");
    // scanf("%[^\n]s",millioaire.name); OR
    strcpy(book.name,"the seven secrets");
    book.prise = 420.00;
    book.pages = 150;
    printf("%s\n",book.name);
    printf("The prise is :%f\n",book.prise);
    printf("pages :%d",book.pages);
    return 0;

}