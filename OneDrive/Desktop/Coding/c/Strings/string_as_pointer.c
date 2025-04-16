#include<stdio.h>
#include<string.h>
int main(){
    char str[] = "harshal";
    char *add = &str[0];
   /*  printf("%p\n",add);
    printf("%p",&str[0]); */
     
    /* while(*add!='\0'){
        printf("%c",*add);
        add++;
      
    } */  

       /*
       char *p = str;
       *p = 'p';
       printf("%s",str);
       */

       /*
      char *ptr = " harshal mahajan ";
      printf("%s\n",ptr);
      ptr = "rajveer mahajan ";
      printf("%s",ptr);
      */

      // COPY ONE STRING TO ANOTHER //

      char s1[] = "Harshal mahajan";
      char *s2 = s1;
      s1[0] = 'M';     /* That prove both s1 and s2 is interconnected to each other*/
      printf("%s",s2);




    return 0;

}