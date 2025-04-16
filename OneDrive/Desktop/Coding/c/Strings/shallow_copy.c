#include<stdio.h>
#include<string.h>
int main(){
    char s1[] = "Harshal mahajan";
      char *s2 = s1;
      s1[0] = 'M';     /* That prove both s1 and s2 is interconnected to each other*/
      printf("%s",s2);              //  it happen in original array //   

    return 0;
}