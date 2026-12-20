#ifndef FILTERS_H
#define FILTERS_H

#include <complex.h>

double calculate_rc_cutoff(double resistance,double capacitance);

double calculate_rl_cutoff(double resistance, double inductance);

double complex low_pass_response(double frequency, double time_constant);

double complex high_pass_response(double frequency, double time_constant);

void rc_filter(void);

void rl_filter(void);

#endif