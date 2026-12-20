"""Launch from the same folder as the original gui.py."""
import math
import cmath
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from gui import analyze, plot, find_engine, BG, PANEL, FIELD, INK, MUTED, BLUE, MINT, GOLD

TOOLS = ["Ohm's law", "Series resistance", "Parallel resistance", "Voltage divider",
         "Current divider", "Complex impedance", "RC filter", "RL filter", "RLC resonance"]
R, L, C, F = "Resistance (Ω)", "Inductance (mH)", "Capacitance (µF)", "Frequency (Hz)"
FIELDS = [
    [("Voltage (V)", "12"), ("Current (A)", "0.012"), (R, "1000")],
    [("Resistors (Ω), comma separated", "100, 220, 330")],
    [("Resistors (Ω), comma separated", "100, 220, 330")],
    [("Input (V)", "12"), ("R1 (Ω)", "1000"), ("R2 (Ω)", "2000")],
    [("Input (A)", "0.03"), ("R1 (Ω)", "1000"), ("R2 (Ω)", "2000")],
    [(R,"100"), (L,"10"), (C,"1"), (F,"1000")],
    [(R,"1000"), (C,"0.1"), (F,"1591.55")],
    [(R,"1000"), (L,"100"), (F,"1591.55")],
    [(R,"10"), (L,"10"), (C,"1")]]
OPTIONS = {0:["Voltage","Current","Resistance"], 5:["RLC","R","L","C"],
           6:["Low-pass","High-pass"], 7:["Low-pass","High-pass"]}
FORMULAS = ["V = I × R", "R = R₁ + R₂ + …", "1/R = 1/R₁ + 1/R₂ + …",
            "Output across R2", "Branches share the same voltage", "Series impedance",
            "τ = RC", "τ = L/R", "Series RLC · output across R"]


def visible(i, mode):
    if i == 0:
        return [j for j in range(3) if j != OPTIONS[0].index(mode)]
    if i == 5 and mode != "RLC":
        return {"R":[0], "L":[1,3], "C":[2,3]}[mode]
    return list(range(len(FIELDS[i])))


def solve(i, mode, raw, engine=None):
    values = []
    for j in visible(i, mode):
        for token in raw[j].split(",") if i in (1,2) else [raw[j]]:
            try:
                x = float(token)
            except ValueError:
                raise ValueError("Check " + FIELDS[i][j][0] + ". Enter numeric values only.")
            if not math.isfinite(x) or not 1e-12 <= x <= 1e12:
                raise ValueError("Use positive values from 1e-12 to 1e12.")
            values.append(x)
    chart = None
    if i == 0:
        a,b = values
        v,amp,r = {"Voltage":(a*b,a,b), "Current":(a,a/b,b), "Resistance":(a,b,a/b)}[mode]
        result = [("Voltage",v,"V"),("Current",amp,"A"),("Resistance",r,"Ω")]
        result.insert(0,result.pop(OPTIONS[0].index(mode)))
        result.append(("Power",v*amp,"W"))
    elif i in (1,2):
        if not 2 <= len(values) <= 8:
            raise ValueError("Enter 2 to 8 resistors separated by commas.")
        eq = sum(values) if i == 1 else 1/sum(1/x for x in values)
        result = [("Equivalent",eq,"Ω"),("Resistors",len(values),"")]
    elif i in (3,4):
        source,a,b = values
        if i == 3:
            result = [("V across R2",source*b/(a+b),"V"),("V across R1",source*a/(a+b),"V"),
                      ("Current",source/(a+b),"A")]
        else:
            result = [("I through R1",source*b/(a+b),"A"),("I through R2",source*a/(a+b),"A"),
                      ("Voltage",source*a*b/(a+b),"V")]
    elif i == 5:
        d = dict(zip(visible(i,mode),values))
        w = math.tau*d.get(3,1)
        z = complex(d.get(0,0), w*d.get(1,0)*1e-3 - (1/(w*d[2]*1e-6) if 2 in d else 0))
        result = [("Magnitude",abs(z),"Ω"),("Phase",math.degrees(cmath.phase(z)),"°"),
                  ("Real",z.real,"Ω"),("Imaginary",z.imag,"Ω")]
    elif i in (6,7):
        chart = analyze(TOOLS[i][:2], mode, *values, engine=engine)
        fc, _, point = chart
        result = [("Cutoff",fc,"Hz"),("Gain",point[1],"dB"),("Phase",point[2],"°")]
    else:
        r,l,c = values
        l *= 1e-3
        c *= 1e-6
        f0 = 1/(math.tau*math.sqrt(l*c))
        q = math.sqrt(l/c)/r
        bw = r/(math.tau*l)
        hi = math.hypot(f0,bw/2)+bw/2
        lo = f0*(f0/hi)
        if q > 1e5:
            raise ValueError("Q is too high to resolve this resonance plot.")
        result = [("Resonance",f0,"Hz"),("Q",q,""),("Bandwidth",bw,"Hz"),
                  ("Lower −3 dB",lo,"Hz"),("Upper −3 dB",hi,"Hz"),("Damping ratio",1/(2*q),"")]
        chart = f0,lo,hi,q
    return result, values, chart


def schematic(ax, parts, parallel, selected):
    """Draw a two-terminal network. Each component is a clickable artist."""
    ax.set_xlim(0, 10.8 if parallel else 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    def wire(x,y):
        ax.plot(x,y,color=MUTED,lw=1.6)
    n = len(parts)
    if parallel:
        wire([.5,9.5],[2.6,2.6])
        wire([.5,9.5],[.4,.4])
    else:
        wire([.5,9.5],[1.5,1.5])
    for index,(symbol,value,key) in enumerate(parts):
        x = .5 + 9*(index+.5)/n
        y = 1.5
        width = min(1.45,6/n)
        if parallel:
            wire([x,x],[.4,2.6])
        else:
            ax.plot([x-width/2,x+width/2],[y,y],color=BG,lw=5)
        color = GOLD if key == selected else MINT
        if symbol == "C":
            xs,ys = [-.5,-.07,-.07,-.07,None,.07,.07,.07,.5],[0,0,.32,-.32,None,-.32,.32,0,0]
        elif symbol == "L":
            xs = [k/100-.5 for k in range(101)]
            ys = [.35*abs(math.sin(4*math.pi*(v+.5))) for v in xs]
        else:
            xs = [-.5,-.4,-.3,-.1,.1,.3,.4,.5]
            ys = [0,0,.19,-.19,.19,-.19,0,0]
        xx = [x+width*v if v is not None else None for v in xs]
        yy = [y+v if v is not None else None for v in ys]
        if parallel:
            ax.plot([x,x],[1.1,1.9],color=BG,lw=5)
            xx,yy = [x+v for v in ys],[y+1.6*v for v in xs]
        line, = ax.plot(xx,yy,color=color,lw=2.3,picker=8)
        line.set_gid(str(key))
        for text,dy in [(symbol,.76),(value,-.76)]:
            item = ax.text(x+(0.28 if parallel else 0),y+dy,text,color=color if dy>0 else INK,ha="left" if parallel else "center",va="center",
                           fontsize=9 if n<5 else 7,picker=True,
                           bbox=dict(facecolor=BG,edgecolor="none",pad=1))
            item.set_gid(str(key))


def draw(fig,i,mode,values,chart,selected=None):
    fig.clear()
    if i in (6,7):
        unit = "µF" if i==6 else "mH"
        plot(fig, f"{TOOLS[i][:2]} {mode}   ·   {values[0]:g} Ω   ·   {values[1]:g} {unit}", *chart)
        return
    if i == 8:
        f0,lo,hi,q = chart
        ax = fig.add_subplot(211,facecolor=BG)
        span = max(math.log(hi/f0)*4,1e-10)
        xs = [span*k/250 for k in range(-250,251)]
        freq = [f0*math.exp(x) for x in xs]
        gain = [-20*math.log10(math.hypot(1,2*q*math.sinh(x))) for x in xs]
        ax.semilogx(freq,gain,color=BLUE,lw=2)
        for x in [lo,hi]:
            ax.axvline(x,color=GOLD,ls="--")
        ax.scatter([f0],[0],color=MINT)
        ax.set_xlabel("Frequency (Hz)",color=MUTED)
        ax.set_ylabel("Gain (dB)",color=MUTED)
        ax.set_xticks([lo,f0,hi], [f"{v:.6g}" for v in (lo,f0,hi)])
        ax.minorticks_off()
        ax.tick_params(colors=INK)
        ax.grid(alpha=.15)
        ax = fig.add_subplot(212)
    else:
        ax = fig.add_subplot(111)
    if i in (1,2,3,4):
        parts = [(f"R{k+1}",f"{x:.4g} Ω",0 if i<3 else k+1)
                 for k,x in enumerate(values if i<3 else values[1:])]
    elif i == 0:
        r = values[0]/values[1] if mode=="Resistance" else values[-1]
        parts = [("R",f"{r:.5g} Ω",0 if mode=="Resistance" else 2)]
    else:
        parts = [("RLC"[j],f"{x:.4g} "+["Ω","mH","µF"][j],j)
                 for j,x in zip(visible(i,mode),values) if j<3]
    schematic(ax,parts,i in (2,4),selected)
    ax.set_title(FORMULAS[i] if i!=5 or mode=="RLC" else mode+" impedance",color=INK,pad=8)


class Dashboard:
    def __init__(self,root):
        self.root = root
        self.engine = find_engine()
        root.title("Circuit Analyzer")
        root.geometry("1190x720")
        root.minsize(990,610)
        root.configure(bg=BG)
        self.data = [[tk.StringVar(value=x) for _,x in fields] for fields in FIELDS]
        self.modes = {i:tk.StringVar(value=opts[0]) for i,opts in OPTIONS.items()}
        side = tk.Frame(root,bg=PANEL,padx=14,pady=18)
        side.pack(side="left",fill="y")
        self.label(side,"Circuit Analyzer",17,INK)
        self.nav = []
        for j,name in enumerate(TOOLS):
            if j in (0,5,6):
                self.label(side,{0:"DC CIRCUITS",5:"AC CIRCUITS",6:"FILTERS & RESONANCE"}[j],9,MUTED,10)
            self.nav.append(self.button(side,name,lambda k=j:self.show(k),PANEL))
        self.inputs = tk.Frame(root,bg=BG,padx=16,pady=18)
        self.inputs.pack(side="left",fill="y")
        self.view = tk.Frame(root,bg=BG,padx=10,pady=14)
        self.view.pack(fill="both",expand=True)
        self.metrics = tk.Frame(self.view,bg=BG)
        self.metrics.pack(fill="x")
        self.fig = Figure(figsize=(6,5),facecolor=BG,layout="constrained")
        self.canvas = FigureCanvasTkAgg(self.fig,master=self.view)
        self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.canvas.mpl_connect("pick_event",self.pick)
        root.bind("<Return>",self.calculate)
        for row in self.data:
            for var in row:
                var.trace_add("write",self.dirty)
        self.show(6)

    def label(self,parent,text,size=10,color=MUTED,top=0):
        w = tk.Label(parent,text=text,bg=parent["bg"],fg=color,anchor="w",font=("Segoe UI",size))
        w.pack(fill="x",pady=(top,3))
        return w

    def button(self,parent,text,cmd,color):
        w = tk.Button(parent,text=text,command=cmd,bg=color,fg=INK,activebackground="#245386",
                      activeforeground=INK,font=("Segoe UI",11),anchor="w",padx=10,pady=6,
                      relief="flat",cursor="hand2")
        w.pack(fill="x",pady=2)
        return w

    def show(self,i):
        self.i = i
        for j,w in enumerate(self.nav):
            w.configure(bg="#21538c" if i==j else PANEL)
        for w in self.inputs.winfo_children():
            w.destroy()
        self.label(self.inputs,TOOLS[i],15,INK)
        self.label(self.inputs,"C engine" if self.engine and i in (6,7) else "Python",10,MINT)
        self.mode = self.modes[i].get() if i in OPTIONS else ""
        if i in OPTIONS:
            if i==0:
                self.label(self.inputs,"Solve for",top=10)
            for opt in OPTIONS[i]:
                self.button(self.inputs,opt,lambda x=opt:self.select(x), "#21538c" if opt==self.mode else FIELD)
        self.entries = {}
        for j in visible(i,self.mode):
            self.label(self.inputs,FIELDS[i][j][0],top=10)
            w = tk.Entry(self.inputs,textvariable=self.data[i][j],bg=FIELD,fg=INK,insertbackground=INK,
                         font=("Segoe UI",12),width=21,relief="flat")
            w.pack(fill="x",ipady=5)
            self.entries[j] = w
        tk.Frame(self.inputs,height=13,bg=BG).pack()
        self.button(self.inputs,"Calculate & Plot" if i>=6 else "Calculate",self.calculate,"#2063bf")
        self.save_btn = self.button(self.inputs,"Save PNG",self.save,FIELD)
        self.note = self.label(self.inputs,"",10,MUTED,8)
        self.note.configure(wraplength=195,justify="left")
        self.calculate()

    def select(self,opt):
        self.modes[self.i].set(opt)
        self.show(self.i)

    def dirty(self,*args):
        self.valid = False
        self.save_btn.configure(state="disabled")
        self.note.configure(text="Press Enter to update.",fg=GOLD)
        for w in self.metrics.winfo_children():
            w.destroy()
        self.fig.clear()
        self.canvas.draw_idle()

    def calculate(self,event=None):
        self.dirty()
        i = self.i
        try:
            result,self.values,self.chart = solve(i,self.mode,[v.get() for v in self.data[i]],self.engine)
            draw(self.fig,i,self.mode,self.values,self.chart)
            self.canvas.draw()
        except (ValueError,ArithmeticError,OSError,subprocess.SubprocessError) as exc:
            self.note.configure(text=str(exc),fg=GOLD)
            return
        cols = 2 if len(result)==4 else len(result) if len(result)<4 else 3
        for j in range(3):
            self.metrics.columnconfigure(j,weight=int(j<cols),uniform="cards" if j<cols else "")
        for j,(name,x,unit) in enumerate(result):
            box = tk.Frame(self.metrics,bg=PANEL,padx=7,pady=5)
            box.grid(row=j//cols,column=j%cols,sticky="ew",padx=3,pady=3)
            self.label(box,name,9)
            self.label(box,f"{x:.6g} {unit}",12,MINT if j==0 else INK)
        hint = "Click a component to edit its value."
        if i in (6,7):
            fc,rows,point = self.chart
            hint = "White dots mark the measurement." if rows[0][0]<=point[0]<=rows[-1][0] else "Measurement outside plot range."
        elif i==0 and self.mode=="Resistance":
            hint = "Change voltage or current to update R."
        elif i==8:
            ratio = result[-1][1]
            hint = ("Critically damped" if math.isclose(ratio,1) else "Underdamped" if ratio<1 else "Overdamped") + " · dashed lines mark half power."
        self.note.configure(text=hint,fg=MUTED)
        self.valid = True
        self.save_btn.configure(state="normal")

    def pick(self,event):
        if not self.valid or event.artist.get_gid() is None:
            return
        key = int(event.artist.get_gid())
        if key in self.entries:
            entry = self.entries[key]
            entry.focus_set()
            entry.selection_range(0,tk.END)
            draw(self.fig,self.i,self.mode,self.values,self.chart,key)
            self.canvas.draw_idle()

    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".png",filetypes=[("PNG","*.png")],
                                             initialfile=TOOLS[self.i].lower().replace(" ","_")+".png")
        if path:
            try:
                self.fig.savefig(path,dpi=200,bbox_inches="tight")
            except OSError as exc:
                messagebox.showerror("Save failed",str(exc))


if __name__ == "__main__":
    app = tk.Tk()
    Dashboard(app)
    app.mainloop()
