// Protocol: engine operation value... -> one metrics line, optional frequency rows.
// Arguments use the same units as the dashboard (ohms, V, A, mH, uF, Hz).
#include <complex.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "circuits.h"
#include "filters.h"

static const double tau = 6.2831853071795864769;

static int fail(const char *message) {
    fprintf(stderr, "%s\n", message);
    return 1;
}

static void filter_row(double f, double t, int high) {
    double complex h = high ? high_pass_response(f, t) : low_pass_response(f, t);
    printf("%.17g %.17g %.17g\n", f, 20*log10(cabs(h)), carg(h)*360/tau);
}

static int resonance(double r, double l, double c) {
    double f = calculate_rlc_resonant_frequency(l,c);
    double q = calculate_rlc_quality_factor(r,l,c);
    double bw = calculate_rlc_bandwidth(r,l);
    if (q > 1e5) return fail("Q exceeds the plot limit of 100000.");
    double upper = hypot(f,bw/2)+bw/2;
    double lower = f*(f/upper);
    printf("%.17g %.17g %.17g %.17g %.17g %.17g\n",f,q,bw,lower,upper,1/(2*q));
    // Sweep symmetrically in log frequency. H = R / (R + jX).
    double span = 2*asinh(0.5/q);
    for (int k=-250; k<=250; ++k) {
        double u = span*k/250;
        printf("%.17g %.17g\n", f*exp(u), -20*log10(hypot(1,2*q*sinh(u))));
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 2) return fail("Launch this engine through dashboard_c.py.");
    const char *op = argv[1];
    if (!strcmp(op,"version")) { puts("circuit-dashboard-1"); return 0; }
    int n=argc-2;
    if (n<1 || n>8) return fail("Expected 1 to 8 inputs.");
    double x[8]={0};
    for (int i=0; i<n; ++i) {
        char *end;
        x[i]=strtod(argv[i+2],&end);
        if (*end || !isfinite(x[i]) || x[i]<1e-12 || x[i]>1e12)
            return fail("Enter values from 1e-12 to 1e12 in the displayed units.");
    }
    double a=x[0], b=x[1], c=x[2];
    if (n==2 && (!strcmp(op,"Voltage") || !strcmp(op,"Current") || !strcmp(op,"Resistance"))) {
        double v=a, amp=b, r=b;
        if (!strcmp(op,"Voltage")) { amp=a; v=calculate_voltage(amp,r); }
        else if (!strcmp(op,"Current")) amp=calculate_current(v,r);
        else r=calculate_resistance(v,amp);
        printf("%.17g %.17g %.17g %.17g\n",v,amp,r,v*amp);
    } else if (n>=2 && (!strcmp(op,"series") || !strcmp(op,"parallel"))) {
        double eq = op[0]=='s' ? calculate_series_resistance(x,n) : calculate_parallel_resistance(x,n);
        printf("%.17g %d\n",eq,n);
    } else if (n==3 && !strcmp(op,"vd")) {
        double total=calculate_series_resistance(x+1,2);
        printf("%.17g %.17g %.17g\n",calculate_voltage_divider(a,c,total),
               calculate_voltage_divider(a,b,total),calculate_current(a,total));
    } else if (n==3 && !strcmp(op,"id")) {
        double eq=calculate_parallel_resistance(x+1,2);
        printf("%.17g %.17g %.17g\n",calculate_current_divider(a,b,eq),
               calculate_current_divider(a,c,eq),calculate_voltage(a,eq));
    } else if ((!strcmp(op,"RLC") && n==4) || (!strcmp(op,"R") && n==1) ||
               ((!strcmp(op,"C") || !strcmp(op,"L")) && n==2)) {
        double complex z;
        if (n==4) z=calculate_resistor_impedance(a)+calculate_inductor_impedance(b*1e-3,x[3])
                    +calculate_capacitor_impedance(c*1e-6,x[3]);
        else if (n==1) z=calculate_resistor_impedance(a);
        else if (op[0]=='L') z=calculate_inductor_impedance(a*1e-3,b);
        else z=calculate_capacitor_impedance(a*1e-6,b);
        printf("%.17g %.17g %.17g %.17g\n",cabs(z),carg(z)*360/tau,creal(z),cimag(z));
    } else if (n==3 && (!strcmp(op,"RC-low") || !strcmp(op,"RC-high") ||
                         !strcmp(op,"RL-low") || !strcmp(op,"RL-high"))) {
        int rc=op[1]=='C', high=op[3]=='h';
        double part=b*(rc?1e-6:1e-3);
        double t=rc ? a*part : part/a;
        double fc=rc ? calculate_rc_cutoff(a,part) : calculate_rl_cutoff(a,part);
        printf("%.17g\n",fc);
        filter_row(c,t,high);
        for (int k=-200;k<=200;++k) filter_row(fc*pow(10,k/100.0),t,high);
    } else if (n==3 && !strcmp(op,"resonance")) {
        return resonance(a,b*1e-3,c*1e-6);
    } else return fail("Check the operation and number of inputs.");
    return ferror(stdout) ? 1 : 0;
}
