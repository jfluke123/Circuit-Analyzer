#include <stdio.h>
#include <math.h>
#include <complex.h>
#include "filters.h"

#define PI 3.14159265358979323846

static void clear_input(void) {
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF);
}

static int read_positive(const char *prompt, double *value) {

    printf("%s", prompt);

    if (scanf("%lf", value) != 1 ||
        !isfinite(*value) || *value <= 0) {

        printf("Invalid input. Enter a positive number.\n");

        clear_input();

        return 0;
        }

    return 1;
}

double calculate_rc_cutoff(double resistance, double capacitance) {

    return 1.0 / (2.0 * PI * resistance * capacitance);
}

double calculate_rl_cutoff(double resistance, double inductance) {

    return resistance / (2.0 * PI * inductance);
}

double complex low_pass_response(double frequency, double time_constant) {

    double omega = 2.0 * PI * frequency;

    return 1.0 / (1.0 + I * omega * time_constant);
}

double complex high_pass_response(double frequency, double time_constant) {

    double omega = 2.0 * PI * frequency;

    return (I * omega * time_constant) / (1.0 + I * omega * time_constant);
}

static int select_filter_type(void) {

    int choice;

    printf("1. Low-pass filter\n");
    printf("2. High-pass filter\n");
    printf("0. Return to main menu\n");
    printf("Enter your selection: ");

    if (scanf("%d", &choice) != 1 || choice < 0 || choice > 2) {

        printf("Invalid selection.\n");
        clear_input();

        return 0;
        }

    return choice;
}

static void print_filter_results(double complex response, double cutoff, double time_constant, double frequency) {

    double magnitude = cabs(response);

    double gain_db = 20.0 * log10(magnitude);

    double phase = carg(response) * 180.0 / PI;

    printf("\n----- FILTER RESULTS -----\n");

    printf("Frequency: %.4f Hz\n", frequency);

    printf("Cutoff frequency: %.4f Hz\n", cutoff);

    printf("Cutoff angular frequency: %.4f rad/s\n",
           2.0 * PI * cutoff);

    printf("Time constant: %.6e s\n", time_constant);

    printf("Transfer function H(jw): %.4f %+.4fj\n",
           creal(response), cimag(response));

    printf("Magnitude: %.4f V/V\n", magnitude);

    printf("Gain: %.4f dB\n", gain_db);

    printf("Phase shift: %.4f degrees\n", phase);
}

void rc_filter(void) {

    double resistance, capacitance, frequency;

    printf("\n---- RC FILTER ANALYSIS ----\n");

    int choice = select_filter_type();

    if (choice == 0)
        return;

    if (!read_positive("Enter resistance (Ohms): ", &resistance))
        return;

    if (!read_positive("Enter capacitance (uF): ", &capacitance))
        return;

    if (!read_positive("Enter frequency (Hz): ", &frequency))
        return;

    // Convert microfarads to farads
    capacitance *= 1e-6;

    double time_constant = resistance * capacitance;

    double cutoff = calculate_rc_cutoff(resistance, capacitance);

    double complex response;

    if (choice == 1)
        response = low_pass_response(frequency, time_constant);
    else
        response = high_pass_response(frequency, time_constant);

    print_filter_results(response, cutoff, time_constant, frequency);
}

void rl_filter(void) {

    double resistance, inductance, frequency;

    printf("\n----- RL FILTER ANALYSIS -----\n");

    int choice = select_filter_type();

    if (choice == 0)
        return;

    if (!read_positive("Enter resistance (Ohms): ", &resistance))
        return;

    if (!read_positive("Enter inductance (mH): ", &inductance))
        return;

    if (!read_positive("Enter frequency (Hz): ", &frequency))
        return;

    // Convert millihenries to henries
    inductance *= 1e-3;

    double time_constant = inductance / resistance;

    double cutoff = calculate_rl_cutoff(resistance, inductance);

    double complex response;

    if (choice == 1)
        response = low_pass_response(frequency,time_constant);
     else
        response = high_pass_response(frequency, time_constant);

    print_filter_results(response, cutoff,
                         time_constant, frequency);
}