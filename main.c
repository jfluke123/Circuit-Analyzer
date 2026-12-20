#include <stdio.h>
#include <stdlib.h>
#include "circuits.h"
#include "filters.h"

void display_menu(void);

int main(void) {

    int choice = -1;

    do {
        display_menu();

        if (scanf("%d", &choice) != 1) {
            printf("Invalid input. Please enter an integer.\n");

            int ch;
            while ((ch = getchar()) != '\n' && ch != EOF);

            if (ch == EOF)
                return 0;

            choice = -1;
            continue;
        }

        if (choice < 0 || choice > 9) {
            printf("Invalid input. Enter a number from 0-9.\n");
            continue;
        }

        switch (choice) {
            case 1:
                printf("Ohm's Law\n");
                ohms_law();
                break;
            case 2:
                printf("Series Resistance\n");
                series_resistance();
                break;
            case 3:
                printf("Parallel Resistance\n");
                parallel_resistance();
                break;
            case 4:
                printf("Voltage Divider\n");
                voltage_divider();
                break;
            case 5:
                printf("Current Divider\n");
                current_divider();
                break;
            case 6:
                printf("Complex Impedance\n");
                complex_impedance();
                break;
            case 7:
                printf("RC Filter Analysis\n");
                rc_filter();
                break;
            case 8:
                printf("RL Filter Analysis\n");
                rl_filter();
                break;
            case 9:
                printf("RLC Resonance\n");
                rlc_resonance();
                break;
            case 0:
                printf("Exiting Circuit Analyzer...\n");
                break;
        }

        printf("\n");

    } while (choice != 0);

    return 0;
}

void display_menu(void) {

    // Print menu options
    printf("===============================\n");
    printf("%23s\n", "CIRCUIT ANALYZER");
    printf("===============================\n");
    printf("1. Ohm's Law\n");
    printf("2. Series Resistance\n");
    printf("3. Parallel Resistance\n");
    printf("4. Voltage Divider\n");
    printf("5. Current Divider\n");
    printf("6. Complex Impedance\n");
    printf("7. RC Filter Analysis\n");
    printf("8. RL Filter Analysis\n");
    printf("9. RLC Resonance\n");
    printf("0. Exit\n");
    printf("===============================\n");
    printf("Enter your selection: ");
}
