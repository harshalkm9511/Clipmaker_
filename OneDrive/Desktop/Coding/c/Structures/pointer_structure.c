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
int main()
{
    pokemon pikachu; // structure variable declaration
    pikachu.hp = 50;
    pikachu.speed = 100;
    pikachu.attack = 60;
    pikachu.tier = 'a';
    strcpy(pikachu.name, "Pikachu");

    pokemon *x = &pikachu;
    printf("%p\n", x);
    printf("%p\n", &pikachu.hp);
    printf("%p\n", &pikachu.speed);
    printf("%p\n", &pikachu.attack);
    printf("%p\n", &pikachu.tier);
    printf("%p\n", &pikachu.name);

    return 0;
}