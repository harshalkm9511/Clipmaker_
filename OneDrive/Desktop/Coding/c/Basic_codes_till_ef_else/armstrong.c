#include<stdio.h>
int main(){
    int i,number , ld , sum;
    number = i;
    sum = 0;
    for( i=1; i<=500; i++){
       if(number !=0){
        ld = number%10;
        sum += ld*ld*ld;
        number = number /10;
       }
       if(sum = number) printf("%d\n",sum);

    }
    return 0;
}
