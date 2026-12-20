// Command-line adapter for gui.py. All inputs use SI units.
#include <stdio.h>
#include <stdlib.h>
#include <complex.h>
#include <math.h>
#include "filters.h"

int main(int argc, char **argv) {
    if (argc != 6) return 1;
    int rc = argv[1][1] == 'C';
    int low = argv[2][0] == 'L';
    double r = strtod(argv[3], NULL);
    double part = strtod(argv[4], NULL);
    double probe = strtod(argv[5], NULL);
    if (!(r > 0 && part > 0 && probe > 0)) return 1;
    double tau = rc ? r * part : part / r;
    double fc = rc ? calculate_rc_cutoff(r, part) : calculate_rl_cutoff(r, part);
    printf("%.17g\n", fc);
    // The last sample is the user's measurement frequency.
    for (int i = 0; i <= 401; ++i) {
        double f = i == 401 ? probe : fc * pow(10.0, (i - 200) / 100.0);
        double complex h = low ? low_pass_response(f, tau) : high_pass_response(f, tau);
        printf("%.17g %.17g %.17g\n", f, creal(h), cimag(h));
    }
    return 0;
}
