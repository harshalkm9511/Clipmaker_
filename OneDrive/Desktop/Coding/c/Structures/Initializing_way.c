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
   /* pikachu.hp = 50;
    pikachu.speed = 100;
    pikachu.attack = 60;
    pikachu.tier = 'a';
    strcpy(pikachu.name, "Pikachu");
    */

    
  // WE CAN INITIALIZE  STRUCTURE VARIABLE AT  DECLARATION
  pokemon pikachu = {50,100,60,'a',"pikachu"};
   
    return 0;
}