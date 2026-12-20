#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <complex.h>

#include "circuits.h"
#include "filters.h"

#define PI 3.14159265358979323846

static int passed = 0;
static int failed = 0;

static void check_result(const char *name,
                         double actual,
                         double expected) {

    double tolerance = 1e-8 * fmax(1.0, fabs(expected));

    if (isfinite(actual) &&
        fabs(actual - expected) <= tolerance) {

        printf("[PASS] %s\n", name);
        passed++;

    } else {

        printf("[FAIL] %s\n", name);
        printf("       Expected: %.10f\n", expected);
        printf("       Actual:   %.10f\n", actual);

        failed++;
    }
}

int main(void) {

    printf("===== CIRCUIT ANALYZER TESTS =====\n\n");

    // Ohm's Law
    check_result("Voltage",
                 calculate_voltage(2, 100), 200);

    check_result("Current",
                 calculate_current(12, 100), 0.12);

    check_result("Resistance",
                 calculate_resistance(24, 0.5), 48);

    // Series and parallel resistance
    double resistors[] = {100, 200, 300};

    check_result("Series resistance",
                 calculate_series_resistance(resistors, 3),
                 600);

    check_result("Parallel resistance",
                 calculate_parallel_resistance(resistors, 3),
                 600.0 / 11.0);

    double short_circuit[] = {100, 0};

    check_result("Parallel short circuit",
                 calculate_parallel_resistance(short_circuit, 2),
                 0);

    // Voltage and current dividers
    check_result("Voltage divider",
                 calculate_voltage_divider(12, 100, 600),
                 2);

    check_result("Current divider",
                 calculate_current_divider(3, 100, 200.0 / 3.0),
                 2);

    // Complex impedance
    double complex zr =
        calculate_resistor_impedance(100);

    check_result("Resistor real impedance",
                 creal(zr), 100);

    check_result("Resistor imaginary impedance",
                 cimag(zr), 0);

    double complex zl =
        calculate_inductor_impedance(0.01, 1000);

    check_result("Inductor reactance",
                 cimag(zl), 20.0 * PI);

    double complex zc =
        calculate_capacitor_impedance(1e-6, 1000);

    check_result("Capacitor reactance",
                 cimag(zc), -1.0 / (0.002 * PI));

    // RC and RL filters
    double rc_cutoff =
        calculate_rc_cutoff(1000, 0.1e-6);

    double rl_cutoff =
        calculate_rl_cutoff(100, 0.01);

    check_result("RC cutoff frequency",
                 rc_cutoff, 10000.0 / (2.0 * PI));

    check_result("RL cutoff frequency",
                 rl_cutoff, 10000.0 / (2.0 * PI));

    double complex lp =
        low_pass_response(rc_cutoff, 0.0001);

    double complex hp =
        high_pass_response(rl_cutoff, 0.0001);

    check_result("Low-pass cutoff magnitude",
                 cabs(lp), 1.0 / sqrt(2));

    check_result("Low-pass cutoff phase",
                 carg(lp) * 180.0 / PI, -45);

    check_result("High-pass cutoff magnitude",
                 cabs(hp), 1.0 / sqrt(2));

    check_result("High-pass cutoff phase",
                 carg(hp) * 180.0 / PI, 45);

    // RLC resonance
    check_result("RLC resonant frequency",
                 calculate_rlc_resonant_frequency(
                     0.01, 10e-6),
                 sqrt(1e7) / (2.0 * PI));

    check_result("RLC quality factor",
                 calculate_rlc_quality_factor(
                     10, 0.01, 10e-6),
                 sqrt(10));

    check_result("RLC bandwidth",
                 calculate_rlc_bandwidth(10, 0.01),
                 1000.0 / (2.0 * PI));

    // Test summary
    printf("\n===== TEST SUMMARY =====\n");

    printf("Passed: %d\n", passed);
    printf("Failed: %d\n", failed);
    printf("Total:  %d\n", passed + failed);

    if (failed > 0)
        return EXIT_FAILURE;

    return EXIT_SUCCESS;
}