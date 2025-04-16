#include<stdio.h>
int main(){
    while('a'<'b'){   //it is the infinity loop because of it not consider the char value , it will consider the ascii value 
    //where the ascii value of a is 97 and b is 98 then 97<98 is the infinity loop and the output will also  becomes the infinity loop. 
        printf("malayam is a palandom");
    }
    return 0;
}