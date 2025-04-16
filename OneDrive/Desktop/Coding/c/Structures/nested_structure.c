#include <stdio.h>
#include <string.h>
#include <stdbool.h>
int main()
{
    typedef struct pokemon
    { // one structure
        char name[20];
        float capacity;
        float dicipline;
        float distraction;
        char output;
    } normal;

    typedef struct legendarypokemon
    { // another structure
        char ability[20];
        normal skils; // one nested structure
    } legendarypokemon;

    typedef struct spcialpokemon
    { // nested structure inside another structure
        char special[20];
        legendarypokemon normal; // two nested structures
    } special;

    special godpokemon;
    strcpy(godpokemon.special, "STUDYHARD");
    strcpy(godpokemon.normal.ability, "HARDWORK");
    strcpy(godpokemon.normal.skils.name, "HARSHAL");
    godpokemon.normal.skils.capacity = 12.0;
    godpokemon.normal.skils.dicipline = 8;
    godpokemon.normal.skils.distraction = 2;
    godpokemon.normal.skils.output = 'B';

    printf("*Brief abilities of pokemon :\n\n");
    printf("*Name of Pokemon : %s\n\n", godpokemon.normal.skils.name);
    printf("*Ability of Pokemon : %s\n\n", godpokemon.normal.ability);
    printf("*Special ability of Pokemon : %s\n\n", godpokemon.special);
    printf("*Capacity of study (hr): %f\n\n", godpokemon.normal.skils.capacity);
    printf("*Dicipline for study (hr): %f\n\n", godpokemon.normal.skils.dicipline);
    printf("*Distraction for study (hr): %f\n\n", godpokemon.normal.skils.distraction);
    printf("*Output of study (Tier:A/B/C): %c\n\n", godpokemon.normal.skils.output);

    return 0;
}