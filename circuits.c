#include <stdio.h>
#include "circuits.h"

double calculate_voltage(double current, double resistance) {
    return current * resistance;
}

double calculate_current(double voltage, double resistance) {
    return voltage / resistance;
}

double calculate_resistance(double voltage, double current) {
    return voltage / current;
}

void ohms_law(void) {
    int choice;
    double voltage, current, resistance;
    printf("\n----- OHM's LAW -----\n");
    printf("1. Calculate Voltage\n");
    printf("2. Calculate Current\n");
    printf("3. Calculate Resistance\n");
    printf("0. Return to main menu\n");

    printf("Enter your selection: ");

    if (scanf("%d", &choice) != 1) {
        printf("Invalid input.\n");

        int ch;
        while ((ch = getchar()) != '\n' && ch != EOF);

        return;
    }

    switch (choice) {
        case 1:
            printf("Enter current (A): ");
            if (scanf("%lf", &current) != 1)
                break;

            printf("Enter resistance (Ohms): ");
            if (scanf("%lf", &resistance) != 1)
                break;

            if (resistance < 0) {
                printf("Resistance cannot be negative.\n");
                break;
            }

            voltage = calculate_voltage(current, resistance);
            printf("Voltage = %.4f V\n", voltage);
            break;

        case 2:
            printf("Enter voltage (V): ");
            if (scanf("%lf", &voltage) != 1)
                break;

            printf("Enter resistance (Ohms): ");
            if (scanf("%lf", &resistance) != 1)
                break;

            if (resistance <= 0) {
                printf("Resistance must be positive.\n");
                break;
            }

            current = calculate_current(voltage, resistance);
            printf("Current = %.4f A\n", current);
            break;

        case 3:
            printf("Enter voltage (V): ");
            if (scanf("%lf", &voltage) != 1)
                break;

            printf("Enter current (A): ");
            if (scanf("%lf", &current) != 1)
                break;

            if (current == 0) {
                printf("Cannot divide by zero current.\n");
                break;
            }

            resistance = calculate_resistance(voltage, current);
            printf("Resistance = %.4f Ohms\n", resistance);
            break;
        case 0:
            break;

        default:
            printf("Invalid selection.\n");
    }

    // Clear remaining input before returning
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF);
}