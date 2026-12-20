#include <stdio.h>
#include "circuits.h"
#include <math.h>
#include <complex.h>

#define PI 3.14159265358979323846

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

double calculate_voltage_divider(double voltage, double resistance, double total_resistance) {

    return voltage * (resistance / total_resistance);
}

double calculate_current_divider(double current, double resistance, double equivalent_resistance) {

    return current * (equivalent_resistance / resistance);
}

void voltage_divider(void) {
    double resistances[MAX_RESISTORS];
    double voltage;

    printf("\n---- VOLTAGE DIVIDER ----\n");

    int count = read_resistors(resistances);

    if (count == 0)
        return;

    double total = calculate_series_resistance(resistances, count);

    if (total <= 0 || !isfinite(total)) {
        printf("Invalid total resistance.\n");
        return;
    }

    printf("Enter source voltage (V): ");

    if (scanf("%lf", &voltage) != 1 || !isfinite(voltage)) {
        printf("Invalid voltage.\n");

        int ch;
        while ((ch = getchar()) != '\n' && ch != EOF);

        return;
    }

    printf("\nTotal resistance = %.4f Ohms\n", total);

    for (int i = 0; i< count; i++) {

        double result = calculate_voltage_divider(voltage, resistances[i], total);

        printf("Voltage across R%d = %.4f V\n", i + 1, result);
    }
}

void current_divider(void) {
    double resistances[MAX_RESISTORS];
    double current;

    printf("\n---- CURRENT DIVIDER ----\n");

    int count = read_resistors(resistances);

    if (count == 0)
        return;

    for (int i = 0; i < count; i++) {
        if (resistances[i] <= 0) {
            printf("All resistances must be positive.\n");
            return;
        }
    }

    double equivalent = calculate_parallel_resistance(resistances, count);

    printf("Enter source current (A): ");

    if (scanf("%lf", &current) != 1 || !isfinite(current)) {
        printf("Invalid current.\n");

        int ch;
        while ((ch = getchar()) != '\n' && ch != EOF);

        return;
    }

    printf("\nEquivalent resistance = %.4f Ohms\n", equivalent);

    for (int i = 0; i < count; i++) {

        double result = calculate_current_divider(current, resistances[i], equivalent);

        printf("Current through R%d = %.4f A\n", i + 1, result);
    }
}

double complex calculate_resistor_impedance(double resistance) {

    return resistance;
}

double complex calculate_inductor_impedance(double inductance, double frequency) {

    double omega = 2.0 * PI * frequency;

    return I * omega * inductance;
}

double complex calculate_capacitor_impedance(double capacitance, double frequency) {

    double omega = 2.0 * PI * frequency;

    return 1.0 / (I * omega * capacitance);
}

static void print_impedance(double complex z) {

    double magnitude = cabs(z);

    printf("Rectangular form: %.4f %+.4fj Ohms\n", creal(z), cimag(z));

    printf("Magnitude: %.4f Ohms\n", magnitude);

    if (magnitude == 0.0) {
        printf("Phase: Undefined\n");
    }
    else {
        double phase = carg(z) * 180.0 / PI;

        printf("Phase: %.4f degrees\n", phase);

        printf("Polar form: %.4f /_%.4f degrees\n", magnitude, phase);
    }

}

void complex_impedance(void) {
    double resistance, inductance, capacitance, frequency;

    printf("\n---- COMPLEX IMPEDANCE ----\n");
    printf("Series RLC Circuit\n");

    printf("Enter frequency (Hz): ");

    if (scanf("%lf", &frequency) != 1 ||
        !isfinite(frequency) || frequency <= 0)
        goto invalid_input;

    printf("Enter resistance (Ohms): ");
    if (scanf("%lf", &resistance) != 1 ||
        !isfinite(resistance) || resistance < 0)
        goto invalid_input;

    printf("Enter inductance (mH, 0 to omit): ");
    if (scanf("%lf", &inductance) != 1 ||
        !isfinite(inductance) || inductance < 0)
        goto invalid_input;

    printf("Enter capacitance (uF, 0 to omit): ");
    if (scanf("%lf", &capacitance) != 1 ||
        !isfinite(capacitance) || capacitance < 0)
        goto invalid_input;

    // Convert to base SI units
    inductance *= 1e-3;
    capacitance *= 1e-6;

    double complex zr = calculate_resistor_impedance(resistance);

    double complex zl = calculate_inductor_impedance(inductance, frequency);

    double complex zc = 0;

    if (capacitance > 0) {
        zc = calculate_capacitor_impedance(capacitance, frequency);
    }

    // Series impedances add
    double complex total = zr + zl + zc;

    printf("\n---- COMPONENT IMPEDANCES ----\n");

    printf("Resistor: %.4f Ohms\n", creal(zr));
    printf("Inductor: %+.4fj Ohms\n", cimag(zl));

    if (capacitance > 0)
        printf("Capacitor: %+.4fj Ohms\n", cimag(zc));
    else
        printf("Capacitor: Omitted\n");

    printf("\n---- TOTAL IMPEDANCE ----\n");

    print_impedance(total);

    if (cimag(total) > 1e-9)
        printf("Circuit type: Inductive\n");
    else if (cimag(total) < -1e-9)
        printf("Circuit type: Capacitive\n");
    else
        printf("Circuit type: Resistive or at resonance\n");

    return;

    invalid_input:
    printf("Invalid input.\n");

    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF);
}



