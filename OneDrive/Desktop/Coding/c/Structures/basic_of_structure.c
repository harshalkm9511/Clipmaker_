#include <stdio.h>
int main()
{
    struct pokemon
    {
        int speed;
        int hp;
        int attack;
        char tier;
        char name[15];
    };
    struct pokemon pikachu;
    pikachu.attack = 60;
    pikachu.hp = 50;
    pikachu.speed = 100;
    pikachu.tier = 'a';
    printf("Enter pikachu name :");
    scanf("%s",pikachu.name);

    struct pokemon charizard;
    charizard.attack = 120;
    charizard.hp = 100;
    charizard.speed = 200;
    charizard.tier = 's';

    struct pokemon mewtwo;
  //  printf("Enter mewtwo attack :");
   // scanf("%d",&mewtwo.attack);   // we can also take inpute
    mewtwo.hp = 50;
    mewtwo.speed = 50;
    mewtwo.tier = 'd';

    printf("The pikachu name is : %s",pikachu.name);

    return 0;
}