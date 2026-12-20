#ifndef CIRCUITS_H
#define CIRCUITS_H
#include <complex.h>

double calculate_voltage(double current, double resistance);

double calculate_current(double voltage, double resistance);

double calculate_resistance(double voltage, double current);

void ohms_law(void);

double calculate_series_resistance(const double resistances[], int count);

double calculate_parallel_resistance(const double resistances[], int count);

void series_resistance(void);

void parallel_resistance(void);

double calculate_voltage_divider(double voltage, double resistance, double total_resistance);

double calculate_current_divider(double current, double resistance, double equivalent_resistance);

void voltage_divider(void);

void current_divider(void);

double complex calculate_resistor_impedance(double resistance);

double complex calculate_inductor_impedance(double inductance, double frequency);

double complex calculate_capacitor_impedance(double capacitance, double frequency);

void complex_impedance(void);

#endif