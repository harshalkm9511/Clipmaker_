#include<stdio.h>
#include<string.h>
int main(){

         /* DEEP COPY OF ARRAY BY LOOP */

 /*   char str1[] = "harshal mahajan";
int size =0;
int i=0;
while(str1[i]!='\0'){
    i++;
    size++;

}
printf("The size of array is : %d\n",size);

char str2[size];
for(int i=0; i<size; i++){
    str2[i] = str1[i];
}
puts(str1);
printf("\n");
puts(str2); */

         /* DEEP COPY OF ARRAY BY POINTER */


    char *s1 = " Google ";
    char *s2;
    s2 = s1;
    s2 = " google";
  
    printf("%s\n",s1);
   printf("%s",s2);


    return 0;
}