#include <stdio.h>
#include "circuits.h"
#include <math.h>

#define MAX_RESISTORS 100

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


static int read_resistors(double resistances[]) {
    int count;
    printf("Enter number of resistors (1-100): ");
    if (scanf("%d", &count) != 1 || count < 1 || count > MAX_RESISTORS) {

        printf("Invalid number of resistors.\n");

        int ch;
        while ((ch = getchar()) != '\n' && ch != EOF);
        return 0;
    }

    for (int i = 0; i < count; i++) {
        printf("Enter R%d (Ohms): ", i + 1);

        if (scanf("%lf", &resistances[i]) != 1 ||
            !isfinite(resistances[i]) ||
            resistances[i] < 0) {

            printf("Invalid resistance.\n");

            int ch;
            while ((ch = getchar()) != '\n' && ch != EOF);

            return 0;
            }
    }

    return count;
}



double calculate_series_resistance(const double resistances[], int count) {
    double total = 0.0;
    for (int i = 0; i < count; i++) {
        total = total + resistances[i];
    }

    return total;
}

double calculate_parallel_resistance(const double resistances[], int count) {
    double sum = 0.0;

    for (int i = 0; i < count; i++) {

        if (resistances[i] == 0)
            return 0.0;

        sum = sum + 1.0 / resistances[i];
    }

    return 1.0 / sum;
}

void series_resistance(void) {
    double resistances[MAX_RESISTORS];

    printf("\n---- SERIES RESISTANCE ----\n");

    int count = read_resistors(resistances);

    if (count == 0)
        return;

    double result = calculate_series_resistance(resistances, count);

    printf("Equivalent resistance = %.4f Ohms\n", result);
}

void parallel_resistance(void) {
    double resistances[MAX_RESISTORS];

    printf("\n---- PARALLEL RESISTANCE ----\n");

    int count = read_resistors(resistances);

    if (count == 0)
        return;

    double result = calculate_parallel_resistance(resistances, count);

    printf("Equivalent resistance = %.4f Ohms\n", result);

}