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
    pokemon pikachu; 
    pikachu.hp = 50;  // UNIO CONSIDER ONLY ONE VARIABLE AT A TIME

    
   /* pikachu.speed = 100;
    pikachu.attack = 60;
    pikachu.tier = 'a';
    strcpy(pikachu.name, "Pikachu");
    */

    
  
  
   
    return 0;
}