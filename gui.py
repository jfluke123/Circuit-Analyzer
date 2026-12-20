import cmath
import math
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parent
BG, PANEL, FIELD = "#0c1422", "#142235", "#21354e"
INK, MUTED, BLUE, MINT, GOLD = "#eef5ff", "#afc1d9", "#65b5ff", "#4adac0", "#ffc36a"


def find_engine():
    name = "Circuit_GUI_Filter" + (".exe" if sys.platform == "win32" else "")
    for folder in ("cmake-build-debug", "build", "build/Debug", "cmake-build-release"):
        path = ROOT / folder / name
        if path.is_file():
            return path
    return None


def analyze(kind, mode, resistance, component, probe, engine=None):
    r, part, probe = map(float, (resistance, component, probe))
    if not all(math.isfinite(v) and 1e-12 <= v <= 1e12 for v in (r, part, probe)):
        raise ValueError("Enter numbers from 1e-12 to 1e12 in the displayed units.")
    part *= 1e-6 if kind == "RC" else 1e-3
    if engine:
        args = [str(engine), kind, mode, str(r), str(part), str(probe)]
        lines = subprocess.check_output(args, text=True, timeout=5).splitlines()
        if len(lines) != 403:
            raise ValueError("Unexpected output from the C program.")
        cutoff = float(lines[0])
        samples = [tuple(map(float, line.split())) for line in lines[1:]]
    else:
        tau = r * part if kind == "RC" else part / r
        cutoff = 1 / (math.tau * tau)
        samples = []
        for f in [cutoff * 10**(i/100) for i in range(-200, 201)] + [probe]:
            s = 1j * f / cutoff
            h = (1 if mode == "Low-pass" else s) / (1 + s)
            samples.append((f, h.real, h.imag))
    rows = []
    for f, real, imag in samples:
        h = complex(real, imag)
        rows.append((f, 20 * math.log10(abs(h)), math.degrees(cmath.phase(h))))
    return cutoff, rows[:-1], rows[-1]


def plot(fig, title, cutoff, rows, reading):
    fig.clear()
    fig.suptitle(title, color=INK, fontsize=13)
    axes = fig.subplots(2, 1, sharex=True)
    for index, (ax, label, color) in enumerate(zip(axes, ["Gain (dB)", "Phase (°)"], [BLUE, MINT]), 1):
        ax.set_facecolor(BG)
        ax.set_ylabel(label, color=INK)
        ax.tick_params(colors=MUTED)
        for spine in ax.spines.values():
            spine.set_color(FIELD)
        ax.grid(True, which="both", color=FIELD, alpha=0.6)
        ax.semilogx([row[0] for row in rows], [row[index] for row in rows], color=color, lw=2.3)
        ax.axvline(cutoff, color=GOLD, ls="--", label=f"Cutoff  {cutoff:,.6g} Hz")
        if index == 1:
            ax.axhline(-10 * math.log10(2), color=MUTED, ls=":")
        if rows[0][0] <= reading[0] <= rows[-1][0]:
            ax.scatter(reading[0], reading[index], color=INK, edgecolor=BG, s=55, zorder=4)
    axes[0].legend(facecolor=PANEL, edgecolor=FIELD, labelcolor=INK, loc="lower center")
    axes[1].set_xlabel("Frequency (Hz)", color=INK)


def main():
    root = tk.Tk()
    root.title("Circuit Analyzer  |  Filter lab")
    root.geometry("1050x680")
    root.minsize(850, 600)
    root.configure(bg=BG)
    engine = find_engine()
    panel = tk.Frame(root, bg=PANEL, padx=22, pady=20)
    panel.pack(side="left", fill="y")
    right = tk.Frame(root, bg=BG, padx=14, pady=14)
    right.pack(fill="both", expand=True)

    def label(parent, text, size=10, color=MUTED):
        widget = tk.Label(parent, text=text, fg=color, bg=parent["bg"],
                          font=("Segoe UI", size), anchor="w")
        widget.pack(fill="x")
        return widget

    label(panel, "Circuit Analyzer", 19, INK)
    label(panel, "C engine" if engine else "Python preview", 10, MINT)
    kind, mode = tk.StringVar(value="RC"), tk.StringVar(value="Low-pass")

    def selector(variable, options):
        group = tk.Frame(panel, bg=PANEL)
        group.pack(fill="x", pady=(14, 5))
        for item in options:
            tk.Radiobutton(group, text=item, variable=variable, value=item, indicatoron=False,
                           bg=FIELD, fg=INK, selectcolor="#235998", activebackground="#336bad",
                           activeforeground=INK, relief="flat", borderwidth=0, pady=8,
                           cursor="hand2", command=select).pack(side="left", expand=True, fill="x")

    def select():
        rc = kind.get() == "RC"
        part_label.configure(text="Capacitance (µF)" if rc else "Inductance (mH)")
        part_entry.configure(textvariable=parts[kind.get()])
        calculate()

    selector(kind, ["RC", "RL"])
    selector(mode, ["Low-pass", "High-pass"])
    r = tk.StringVar(value="1000")
    parts = {"RC": tk.StringVar(value="0.1"), "RL": tk.StringVar(value="100")}
    f = tk.StringVar(value="1000")

    def field(name, var):
        heading = label(panel, name)
        entry = tk.Entry(panel, textvariable=var, font=("Segoe UI", 13), bg=FIELD,
                         fg=INK, insertbackground=INK, relief="flat", width=22)
        entry.pack(fill="x", ipady=6, pady=(3, 10))
        return heading, entry

    field("Resistance (Ω)", r)
    part_label, part_entry = field("Capacitance (µF)", parts["RC"])
    field("Measurement frequency (Hz)", f)
    fig = Figure(figsize=(6, 5), facecolor=BG, layout="constrained")
    result = label(right, "", 13, INK)
    canvas = FigureCanvasTkAgg(fig, master=right)
    canvas.get_tk_widget().pack(fill="both", expand=True)

    def calculate(event=None):
        try:
            part = parts[kind.get()].get()
            fc, data, point = analyze(kind.get(), mode.get(), r.get(), part, f.get(), engine)
            unit = "µF" if kind.get() == "RC" else "mH"
            title = f"{kind.get()} {mode.get()}   •   {r.get()} Ω   •   {part} {unit}"
            plot(fig, title, fc, data, point)
            canvas.draw()
            result.configure(text=f"At {point[0]:.6g} Hz      {point[1]:.3f} dB      {point[2]:+.2f}°")
            outside = not data[0][0] <= point[0] <= data[-1][0]
            status.configure(text="Measurement outside plot range." if outside else "White dots mark your frequency.", fg=MUTED)
            save_button.configure(state="normal")
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            status.configure(text=str(exc), fg=GOLD)
            result.configure(text="Check inputs. Plot shows previous results.")
            save_button.configure(state="disabled")

    def save():
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")],
                                             initialfile=kind.get().lower()+"_"+mode.get().lower().replace("-", "_")+".png")
        if path:
            try:
                fig.savefig(path, dpi=200, bbox_inches="tight")
            except OSError as exc:
                messagebox.showerror("Save failed", str(exc))

    def button(text, action, color):
        widget = tk.Button(panel, text=text, command=action, bg=color, fg=INK, relief="flat",
                           font=("Segoe UI", 11, "bold"), pady=7, cursor="hand2")
        widget.pack(fill="x", pady=4)
        return widget

    button("Calculate & Plot", calculate, "#2063bf")
    save_button = button("Save PNG", save, FIELD)
    status = label(panel, "")
    status.configure(wraplength=215, justify="left")

    def dirty(*args):
        status.configure(text="Press Enter to update the plot.", fg=GOLD)
        save_button.configure(state="disabled")

    for var in [r, f, *parts.values()]:
        var.trace_add("write", dirty)
    root.bind("<Return>", calculate)
    calculate()
    root.mainloop()


if __name__ == "__main__":
    main()
