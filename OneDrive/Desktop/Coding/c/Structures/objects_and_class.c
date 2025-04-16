#include<stdio.h>
int main(){
    struct pokemon{
        int hp;
        int attact;
        int speed;
    };
    

    struct legendrypokemon{
        int specialattact;
        struct pokemon x;
    };

    return 0;
}