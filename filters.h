#ifndef FILTERS_H
#define FILTERS_H

#include <complex.h>

double calculate_rc_cutoff(double resistance,double capacitance);

double calculate_rl_cutoff(double resistance, double inductance);

double complex low_pass_response(double frequency, double time_constant);

double complex high_pass_response(double frequency, double time_constant);

void rc_filter(void);

void rl_filter(void);

double calculate_rlc_resonant_frequency(double inductance, double capacitance);

double calculate_rlc_quality_factor(double resistance, double inductance, double capacitance);

double calculate_rlc_bandwidth(double resistance, double inductance);

void rlc_resonance(void);

#endif