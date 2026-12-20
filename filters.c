#include <stdio.h>
#include <math.h>
#include <complex.h>
#include "filters.h"

#define PI 3.14159265358979323846
static void export_bode_csv(double time_constant,double cutoff, int filter_type);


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

    export_bode_csv(time_constant, cutoff, choice);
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

    print_filter_results(response, cutoff, time_constant, frequency);

    export_bode_csv(time_constant, cutoff, choice);
}

double calculate_rlc_resonant_frequency(double inductance, double capacitance) {

    return 1.0 / (2.0 * PI * sqrt(inductance * capacitance));
}

double calculate_rlc_quality_factor(double resistance, double inductance, double capacitance) {

    return sqrt(inductance / capacitance) / resistance;
}

double calculate_rlc_bandwidth(double resistance, double inductance) {

    return resistance / (2.0 * PI * inductance);
}

void rlc_resonance(void) {

    double resistance, inductance, capacitance;

    printf("\n----- RLC RESONANCE ANALYSIS -----\n");
    printf("Series RLC Circuit\n");

    if (!read_positive("Enter resistance (Ohms): ", &resistance))
        return;

    if (!read_positive("Enter inductance (mH): ", &inductance))
        return;

    if (!read_positive("Enter capacitance (uF): ", &capacitance))
        return;

    // Convert to base SI units
    inductance *= 1e-3;
    capacitance *= 1e-6;

    // Resonant frequency
    double f0 = calculate_rlc_resonant_frequency(inductance, capacitance);

    double omega0 = 2.0 * PI * f0;

    // Damping calculations
    double alpha = resistance / (2.0 * inductance);

    double zeta = alpha / omega0;

    double critical_resistance = 2.0 * sqrt(inductance / capacitance);

    // Quality factor
    double q = calculate_rlc_quality_factor(resistance, inductance, capacitance);

    // Bandwidth in Hz
    double bandwidth = calculate_rlc_bandwidth(resistance, inductance);

    // Half-power angular frequencies
    double root = hypot(alpha, omega0);

    double omega_high = root + alpha;

    double omega_low = omega0 * (omega0 / omega_high);

    // Convert to Hz
    double f_low = omega_low / (2.0 * PI);
    double f_high = omega_high / (2.0 * PI);

    printf("\n----- RESONANCE RESULTS -----\n");

    printf("Resonant frequency: %.4f Hz\n", f0);

    printf("Resonant angular frequency: %.4f rad/s\n", omega0);

    printf("Impedance at resonance: %.4f Ohms\n", resistance);

    printf("Quality factor: %.4f\n", q);

    printf("Bandwidth: %.4f Hz\n", bandwidth);

    printf("Lower half-power frequency: %.4f Hz\n", f_low);

    printf("Upper half-power frequency: %.4f Hz\n", f_high);

    printf("\n----- DAMPING ANALYSIS -----\n");

    printf("Damping coefficient: %.4f 1/s\n", alpha);

    printf("Damping ratio: %.4f\n", zeta);

    printf("Critical resistance: %.4f Ohms\n", critical_resistance);

    if (fabs(zeta - 1.0) < 1e-9) {

        printf("Damping type: Critically damped\n");

    } else if (zeta < 1.0) {

        double omega_d = sqrt(omega0 * omega0 - alpha * alpha);

        double f_d = omega_d / (2.0 * PI);

        printf("Damping type: Underdamped\n");

        printf("Damped angular frequency: %.4f rad/s\n",
               omega_d);

        printf("Damped frequency: %.4f Hz\n", f_d);

    } else {

        printf("Damping type: Overdamped\n");
    }
}

static void export_bode_csv(double time_constant,double cutoff, int filter_type) {

    FILE *file = fopen("bode_data.csv", "w");

    if (file == NULL) {
        printf("Error creating Bode data file.\n");
        return;
    }

    int num_points = 401;

    fprintf(file,"frequency_hz,magnitude_db,phase_deg,cutoff_hz\n");

    for (int i = 0; i < num_points; i++) {

        double exponent = -2.0 + 4.0 * i / (num_points - 1);

        double frequency = cutoff * pow(10.0, exponent);

        double complex response;

        if (filter_type == 1)
            response = low_pass_response(frequency,time_constant);
        else
            response = high_pass_response(frequency,time_constant);

        double magnitude_db = 20.0 * log10(cabs(response));

        double phase = carg(response) * 180.0 / PI;

        fprintf(file, "%.12g,%.12g,%.12g,%.12g\n",frequency, magnitude_db, phase, cutoff);
    }

    if (fclose(file) != 0) {
        printf("Error saving Bode data.\n");
        return;
    }

    printf("\nBode data exported to bode_data.csv\n");
}