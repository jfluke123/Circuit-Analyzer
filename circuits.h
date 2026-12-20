#ifndef CIRCUITS_H
#define CIRCUITS_H

double calculate_voltage(double current, double resistance);

double calculate_current(double voltage, double resistance);

double calculate_resistance(double voltage, double current);

void ohms_law(void);

double calculate_series_resistance(const double resistances[], int count);

double calculate_parallel_resistance(const double resistances[], int count);

void series_resistance(void);

void parallel_resistance(void);

#endif