#include<stdio.h>

int main(){
    void india(); // <====== prototype_syntax_of_function
    india();       // <====== function_name
    return 0;
}
void india(){
    printf("You are in india ");
    void australia();     // <====== prototype_syntax_of_function
    australia();         // <====== function_name
    return;
}
void australia(){
    printf("You are in australia");
    void england();       // <====== prototype_syntax_of_function
    england();          // <====== function_name
    return;
}
void england(){
    printf("You are in England");
    return;
}