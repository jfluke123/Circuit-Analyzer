# Circuit Analyzer

[![Circuit Analyzer CI](https://github.com/jfluke123/Circuit-Analyzer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/jfluke123/Circuit-Analyzer/actions/workflows/ci.yml)
[![Download for Windows](https://img.shields.io/badge/Download-Windows-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/jfluke123/Circuit-Analyzer/releases/download/v1.0.0/CircuitAnalyzer.exe)

Circuit Analyzer is a desktop calculator for exploring DC circuits, AC impedance, and filter response. Choose one of nine tools, enter component values, and view the results alongside a circuit diagram. For RC and RL filters, the dashboard also plots gain and phase and marks the frequency you select.

I built this project to connect what I learned in circuits and C programming at the University of Maryland. I wanted to see how changing a component value moves a filter's cutoff frequency and check the result against a hand calculation.

![Ohm's law dashboard showing a 12 V source, a 1 kΩ resistor, 12 mA of current, and 144 mW of power](examples/dashboard.webp)

## What you can calculate

| Tool | Results |
| --- | --- |
| Ohm's law | Solve for voltage, current, or resistance and calculate power |
| Series resistance | Equivalent resistance for 2–8 resistors |
| Parallel resistance | Equivalent resistance for 2–8 resistors |
| Voltage divider | Voltage across each resistor and current through the pair |
| Current divider | Current through each branch and voltage across the pair |
| Complex impedance | Real and imaginary parts, magnitude, and phase for R, L, C, or series RLC |
| RC filter | Low-pass or high-pass cutoff, gain, phase, and Bode plots |
| RL filter | Low-pass or high-pass cutoff, gain, phase, and Bode plots |
| Series RLC resonance | Resonant frequency, quality factor, bandwidth, half-power frequencies, and damping ratio |

The dashboard models ideal components in the configurations shown. Enter positive values in the displayed units. Inductance uses millihenries (mH) and capacitance uses microfarads (µF).

## Getting started

You need a C11 compiler with complex-number support (such as GCC), CMake 3.20 or newer, and Python 3.12 with Tkinter and Matplotlib. Python 3.12 is the version used in the CI workflow.

```bash
git clone https://github.com/jfluke123/Circuit-Analyzer.git
cd Circuit-Analyzer
python -m pip install -r requirements.txt
```

### Build and launch with CLion on Windows

1. Open the cloned folder in CLion and let CMake load.
2. Select the Debug profile and the **Circuit_Dashboard** target. Click **Build** (the hammer icon).
3. From Git Bash in the project folder, launch the desktop interface.

```bash
python dashboard.py
```

### Build and launch from a terminal

With CMake and GCC available on your PATH, run the following from the project folder.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build --config Debug
python dashboard.py
```

On systems where Python is installed as `python3`, use that command throughout. If the dashboard reports **Engine unavailable**, rebuild the C target and click **Calculate**. The dashboard looks for the executable in `build/` and `cmake-build-*/`, including their Debug and Release subfolders.

## Try an RC low-pass filter

Select **RC filter → Low-pass**. Enter **1000 Ω**, **0.1 µF**, and **1591.55 Hz**, then click **Calculate & Plot**.

The cutoff frequency is

$$
f_c = \frac{1}{2\pi RC} = \frac{1}{2\pi(1000)(0.1 \times 10^{-6})} \approx 1591.55\ \text{Hz}
$$

At cutoff, expect **−3.010 dB** of gain and **−45°** of phase. Switch to **High-pass** with the same inputs. The gain stays the same at cutoff, and the phase changes to **+45°**.

| RC low-pass | RC high-pass |
| --- | --- |
| ![Low-pass response with decreasing gain at high frequencies](examples/rc_low_pass.png) | ![High-pass response with decreasing gain at low frequencies](examples/rc_high_pass.png) |

Try doubling the capacitance to **0.2 µF**. The cutoff moves to about **795.77 Hz**. The dashed line marks the new cutoff, while the white dots stay at your measurement frequency. Use **Save PNG** to export the figure.

## How it works

- [dashboard.py](dashboard.py) handles navigation, input validation, and interactive circuit diagrams. It starts the compiled C engine for each calculation.
- [dashboard_engine.c](dashboard_engine.c) reads the selected operation and inputs, calls the calculation functions, and returns numerical results and frequency samples to Python.
- [circuits.c](circuits.c) and [filters.c](filters.c) provide the circuit and filter calculations shared by the dashboard and the command-line program.
- [plotting.py](plotting.py) draws the Bode plots. [bode_plot.py](bode_plot.py) is a separate plotting script for CSV data exported by the command-line program.

To use the text menu instead, build and run the **Circuit_Analyzer** target in CLion.

## Testing

After building all targets in `build/`, run both test suites from the project folder.

```bash
ctest --test-dir build -C Debug --verbose --no-tests=error
python check_dashboard.py
```

If you use CLion's default Debug folder, build **Circuit_Tests** and **Circuit_Dashboard**, then substitute `cmake-build-debug` for `build` in the CTest command.

| Suite | Coverage |
| --- | --- |
| [tests.c](tests.c) | 21 numerical checks grouped into one CTest test |
| [check_dashboard.py](check_dashboard.py) | 16 integration cases across all nine tools, including the Python-to-C connection |

The [GitHub Actions workflow](.github/workflows/ci.yml) builds the project and runs both suites on Ubuntu for pushes to `main` and pull requests targeting `main`. The integration tests exercise calculations without opening the desktop window.

## Technologies Used

| Technology | Role |
| --- | --- |
| C11 | Circuit calculations, complex arithmetic, and frequency sweeps |
| Python and Tkinter | Desktop interface and communication with the C executable |
| Matplotlib | Circuit diagrams, Bode plots, and PNG export |
| CMake and CTest | Building executables and running C tests |
| Git, GitHub, and GitHub Actions | Version control, pull requests, and automated testing |
| ChatGPT (AI-assisted development) | Helped generate and debug code, design the GUI, write tests, and prepare documentation |

## Author

[Jack Fluke](https://github.com/jfluke123) · Electrical Engineering, University of Maryland, College Park
