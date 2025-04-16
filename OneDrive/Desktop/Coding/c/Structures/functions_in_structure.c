#include<stdio.h>
#include<string.h>

typedef struct pokemon{  //global structure declaration
    int hp;
    int speed;
    int attack;
    char tier;
    char name[15];
}pokemon;

void printpokemon (pokemon p){
    printf("%d\n",p.hp);
    printf("%d\n",p.speed);
    printf("%c\n",p.tier);
    printf("%s\n",p.name);
    p.attack = 10; // this will not change the original value of attack in main function
    printf("%d\n",p.attack);
}
int main(){

   pokemon pikachu;
   pikachu.hp = 50;
   pikachu.speed = 100;
    pikachu.attack = 60;
    pikachu.tier = 'a';
    strcpy(pikachu.name,"Pikachu");

    printpokemon(pikachu);
    printf("%d\n",pikachu.attack); // this will print the original value of attack in main function

    return 0;
}