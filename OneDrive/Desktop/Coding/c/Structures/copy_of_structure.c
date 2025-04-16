#include <stdio.h>
#include <string.h>
int main()
{
    typedef struct pokemon
    {
        int hp;
        int attack;
        int speed;
        char name[15];
        char tier;
    } pokemon;
    // Declaring structure variable a and b of type pokemon
    pokemon a, b;
    a.hp = 100;
    a.attack = 50;
    a.speed = 30;
    strcpy(a.name, "venusaur");
    a.tier = 'A';

    b = a;                       // Copying structure a to b
    strcpy(b.name, "bulbasaur"); // Changing name of b to bulbasaur

    printf("Name of b :%s\n", b.name);
    printf("hp of b :%d", b.hp);
    printf("\nAttack of b :%d", b.attack);
    printf("\nSpeed of b :%d", b.speed);
    return 0;
}