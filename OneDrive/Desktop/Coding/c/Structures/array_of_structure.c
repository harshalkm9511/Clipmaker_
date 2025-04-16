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
    pokemon arr[3];
    arr[0].hp = 100;
    arr[0].attack = 50;
    arr[0].speed = 30;
    strcpy(arr[0].name, "Pikachu");
    arr[0].tier = 'A';

    arr[1].hp = 80;
    arr[1].attack = 60;
    arr[1].speed = 40;
    strcpy(arr[1].name, "Bulbasaur");
    arr[1].tier = 'B';

    arr[2].hp = 90;
    arr[2].attack = 70;
    arr[2].speed = 50;
    strcpy(arr[2].name, "Charmander");
    arr[2].tier = 'C';

    for (int i = 0; i < 3; i++)
    {
        printf("Name :%s\n", arr[i].name);
        printf("Hp :%d\n", arr[i].hp);
        printf("Attack :%d\n", arr[i].attack);
        printf("Speed :%d\n", arr[i].speed);
        printf("Tier :%c\n", arr[i], arr[i].tier);
        printf("\n");
    }

    return 0;
}