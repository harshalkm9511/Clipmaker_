#include<stdio.h>
int main(){
    int n;
    printf(" Chalaa panipuri khauyaa \n\n Bhaiyaa panipuri dya barkaa\n\n Kiti rupayachi paahije :");
    scanf("%d",&n);
    switch(n){
        case 10 :
        printf("10 me pach panipuri milegi\n");
        break;
        case 20:
        printf("20 me das panipuri milegi\n");
        break;
        case 30:
        printf("30 me 15 panipuri milege \n");
        break;
        default :
        printf("chala dusre dukan bhaghu\n");
        break;
    }
    return 0;

}