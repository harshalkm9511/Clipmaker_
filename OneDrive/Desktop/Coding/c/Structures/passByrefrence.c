#include <stdio.h>
#include <string.h>

typedef struct pokemon
{ // global structure declaration
    int hp;
    int speed;
    int attack;
    char tier;
    char name[15];
} pokemon;

void change(pokemon *p)
{                     // passing structure by reference
    (*p).attack = 10; // this vill chnge the oroginal value of function
    (*p).hp = 20;
    p->speed = 30; // (*p).speed = 30; ==> p->speed = 30;
    p->tier = 'b';
    strcpy(p->name, "Pikachu2");
}
int main()
{

    pokemon pikachu;
    pikachu.hp = 50;
    pikachu.speed = 100;
    pikachu.attack = 60;
    pikachu.tier = 'a';
    strcpy(pikachu.name, "Pikachu");

    change(&pikachu); // this will not change the original value  in main function

    printf("%d\n", pikachu.attack);
    printf("%d\n", pikachu.hp);
    printf("%d\n", pikachu.speed);
    printf("%c\n", pikachu.tier);
    printf("%s\n", pikachu.name);

    return 0;
}