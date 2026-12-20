"""Circuit Analyzer desktop UI. All electrical results come from Circuit_Dashboard."""
import math
import os, sys
from pathlib import Path
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from plotting import plot, BG, PANEL, FIELD, INK, MUTED, BLUE, MINT, GOLD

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


ROOT = Path(__file__).resolve().parent
BUILD = "Build Circuit_Dashboard in CLion, then click Calculate."
METRICS = [
    [("Voltage","V"),("Current","A"),("Resistance","Ω"),("Power","W")],
    [("Equivalent","Ω"),("Resistors","")],
    [("Equivalent","Ω"),("Resistors","")],
    [("V across R2","V"),("V across R1","V"),("Current","A")],
    [("I through R1","A"),("I through R2","A"),("Voltage","V")],
    [("Magnitude","Ω"),("Phase","°"),("Real","Ω"),("Imaginary","Ω")],
    [("Cutoff","Hz"),("Gain","dB"),("Phase","°")],
    [("Cutoff","Hz"),("Gain","dB"),("Phase","°")],
    [("Resonance","Hz"),("Q",""),("Bandwidth","Hz"),("Lower −3 dB","Hz"),
     ("Upper −3 dB","Hz"),("Damping ratio","")]]


def invoke(path,*args):
    proc = subprocess.run([str(path),*args],capture_output=True,text=True,timeout=6,
                          creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    if proc.returncode:
        raise ValueError(proc.stderr.strip() or BUILD)
    return proc.stdout.strip()


def find_engine():
    name = "Circuit_Dashboard" + (".exe" if os.name=="nt" else "")
    paths = [p for d in [ROOT/"build",*ROOT.glob("cmake-build-*")]
             for p in (d/name,d/"Debug"/name,d/"Release"/name) if p.is_file()]
    if not paths:
        raise ValueError(BUILD)
    path = max(paths,key=lambda p:p.stat().st_mtime)
    for file in ("dashboard_engine.c","circuits.c","filters.c","filters.h","circuits.h"):
        source = ROOT/file
        if source.exists() and source.stat().st_mtime > path.stat().st_mtime+1:
            raise ValueError("C sources have changed. "+BUILD)
    if invoke(path,"version")!="circuit-dashboard-1":
        raise ValueError("Incompatible engine. "+BUILD)
    return path


def solve(i,mode,raw,engine):
    values = []
    for j in visible(i,mode):
        for token in raw[j].split(",") if i in (1,2) else [raw[j]]:
            try:
                x = float(token)
            except ValueError:
                raise ValueError("Check "+FIELDS[i][j][0]+". Enter numbers only.")
            if not math.isfinite(x) or not 1e-12 <= x <= 1e12:
                raise ValueError("Use positive values from 1e-12 to 1e12.")
            values.append(x)
    if i in (1,2) and not 2 <= len(values) <= 8:
        raise ValueError("Enter 2 to 8 resistors separated by commas.")
    op = [mode,"series","parallel","vd","id",mode,"RC","RL","resonance"][i]
    if i in (6,7):
        op += "-low" if mode=="Low-pass" else "-high"
    rows = [list(map(float,line.split())) for line in
            invoke(engine,op,*map(str,values)).splitlines()]
    expected = [1]+[3]*402 if i in (6,7) else [6]+[2]*501 if i==8 else [len(METRICS[i])]
    if list(map(len,rows)) != expected or not all(math.isfinite(x) for row in rows for x in row):
        raise ValueError("Unexpected calculation output. "+BUILD)
    nums = rows[0]
    chart = None
    if i in (6,7):
        chart = nums[0],rows[2:],rows[1]
        nums = nums+rows[1][1:]
    elif i==8:
        chart = rows[1:]
    result = [(name,x,unit) for (name,unit),x in zip(METRICS[i],nums)]
    if i==0:
        result.insert(0,result.pop(OPTIONS[0].index(mode)))
    return result,values,chart


def schematic(ax,i,mode,values,result,selected):
    """Draw the actual connection order and mark the measurement nodes."""
    from matplotlib.patches import Circle
    ax.set_xlim(-.5,12.6)
    ax.set_ylim(-.75,4.45)
    ax.set_aspect("equal",adjustable="box")
    ax.axis("off")

    def wire(xs,ys,color=MUTED):
        ax.plot(xs,ys,color=color,lw=1.6,solid_capstyle="round")

    def text(x,y,s,color=INK,size=9,key=None):
        item=ax.text(x,y,s,color=color,fontsize=size,ha="center",va="center")
        if key is not None:
            item.set_picker(True)
            item.set_gid(str(key))

    def node(x,y):
        ax.scatter([x],[y],s=17,color=GOLD,zorder=5)

    def part(x,y,w,symbol,label,key,vertical=False):
        color=GOLD if selected==key else MINT
        if symbol=="C":
            u=[-.5,-.07,-.07,-.07,None,.07,.07,.07,.5]
            v=[0,0,.28,-.28,None,-.28,.28,0,0]
        elif symbol=="L":
            u=[k/100-.5 for k in range(101)]
            v=[.29*abs(math.sin(4*math.pi*(t+.5))) for t in u]
        else:
            u=[-.5,-.36,-.30,-.18,-.06,.06,.18,.30,.36,.5]
            v=[0,0,.17,-.17,.17,-.17,.17,-.17,0,0]
        xs=[None if a is None else x+(b if vertical else w*a) for a,b in zip(u,v)]
        ys=[None if a is None else y+(w*a if vertical else b) for a,b in zip(u,v)]
        line,=ax.plot(xs,ys,color=color,lw=2.2)
        if key is not None:
            line.set_picker(7)
            line.set_gid(str(key))
        if vertical:
            text(x+1,y+.24,symbol,color,9,key)
            text(x+1,y-.24,label,INK,8,key)
        else:
            text(x,y+.55,symbol,color,9,key)
            text(x,y-.60,label,INK,8,key)

    if i in (1,2):
        n=len(values)
        for k,x in enumerate(values):
            step=11/n
            center=.5+step*(k+.5)
            name=f"R{k+1}"
            if i==1:
                part(center,2,step,name,f"{x:.3g}Ω",k)
            else:
                wire([.5,11.5],[3.2,3.2])
                wire([.5,11.5],[.7,.7])
                if n<=4:
                    part(center,1.95,2.5,name,"",k,True)
                if n>4:
                    wire([center,center],[.7,1.25])
                    wire([center,center],[2.65,3.2])
                    line,=ax.plot([center+d for d in (0,.16,-.16,.16,-.16,0)],
                                  [1.25,1.53,1.81,2.09,2.37,2.65],color=GOLD if selected==k else MINT,lw=2,picker=7)
                    line.set_gid(str(k))
                    text(center,3.74,name,MINT,9,k)
                text(center,.22,f"{x:.3g}Ω",INK,8,k)
                node(center,3.2)
                node(center,.7)
        for x,y in ([(.5,2),(11.5,2)] if i==1 else [(.5,3.2),(.5,.7)]):
            node(x,y)
        return

    # Input source, return wire and ground reference.
    wire([1,1],[0,1.05])
    wire([1,1],[1.95,3])
    ax.add_patch(Circle((1,1.5),.45,fill=False,color=BLUE,lw=1.8))
    if i==4:
        ax.annotate("",xy=(1,1.85),xytext=(1,1.15),arrowprops=dict(arrowstyle="->",color=BLUE))
    elif i>=5:
        text(1,1.52,"∿",BLUE,16)
    else:
        text(1,1.68,"+",BLUE,10)
        text(1,1.32,"−",BLUE,10)
    text(1,3.56,"I in" if i==4 else "V in",BLUE)
    wire([1,9],[0,0])
    wire([5,5],[0,-.2])
    for k in range(3):
        w=.38-.12*k
        wire([5-w,5+w],[-.2-.14*k]*2)
    if i==4:
        wire([1,9],[3,3])
        for j,x in enumerate((4,9)):
            part(x,1.5,3,"R"+str(j+1),f"{values[j+1]:g}Ω",j+1,True)
            node(x,3)
            node(x,0)
            text(x,3.64,f"I{j+1} ↓",GOLD)
        return
    if i==0:
        r=next(value for name,value,unit in result if name=="Resistance")
        parts=[("R",f"{r:.4g}Ω",None if mode=="Resistance" else 2)]
    elif i==3:
        parts=[("R1",f"{values[1]:g}Ω",1),("R2",f"{values[2]:g}Ω",2)]
    elif i in (6,7):
        rc=i==6
        parts=[("R",f"{values[0]:g}Ω",0),("C" if rc else "L",f"{values[1]:g}"+("µF" if rc else "mH"),1)]
        if rc != (mode=="Low-pass"):
            parts.reverse()
    else:
        parts=[("RLC"[j],f"{v:g}"+["Ω","mH","µF"][j],j) for j,v in zip(visible(i,mode),values) if j<3]
        if i==8:
            parts=parts[1:]+parts[:1]
    top=parts[:-1]
    if top:
        for k,spec in enumerate(top):
            step=8/len(top)
            part(1+step*(k+.5),3,step,*spec)
    else:
        wire([1,9],[3,3])
    part(9,1.5,3,*parts[-1],True)
    if i in (3,6,7,8):
        wire([9,11],[3,3])
        node(9,3)
        node(11,3)
        text(11,3.58,"V out",GOLD)


def draw(fig,i,mode,values,chart,result,selected=None):
    fig.clear()
    if i in (6,7):
        plot(fig, f"{TOOLS[i]} · {mode} · {values[2]:g} Hz", *chart)
        gain,phase=fig.axes
        grid=fig.add_gridspec(3,1,height_ratios=[1,1,1])
        gain.set_subplotspec(grid[0])
        phase.set_subplotspec(grid[1])
        ax=fig.add_subplot(grid[2])
    elif i==8:
        f0,_,_,lo,hi,_=[v for _,v,_ in result]
        graph=fig.add_subplot(211,facecolor=BG)
        graph.semilogx(*zip(*chart),color=BLUE,lw=2)
        for x in (lo,hi):
            graph.axvline(x,color=GOLD,ls="--")
        graph.scatter([f0],[0],color=MINT)
        graph.set_xticks([lo,f0,hi],[f"{v:.7g}" for v in (lo,f0,hi)])
        graph.minorticks_off()
        graph.set_xlabel("Frequency (Hz)",color=MUTED)
        graph.set_ylabel("Gain (dB)",color=MUTED)
        graph.tick_params(colors=INK)
        graph.grid(alpha=.15)
        ax=fig.add_subplot(212)
        fig.suptitle("Series RLC · voltage across R",color=INK)
    else:
        fig.suptitle(FORMULAS[i] if i!=5 or mode=="RLC" else mode+" impedance",color=INK)
        ax=fig.add_subplot(111)
    schematic(ax,i,mode,values,result,selected)
class Dashboard:
    def __init__(self,root):
        self.root = root
        self.engine = None
        root.title("Circuit Analyzer")
        root.geometry("1190x720")
        root.minsize(1020,660)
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
                      activeforeground=INK,font=("Segoe UI",10),anchor="w",padx=10,pady=4,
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
        self.badge = self.label(self.inputs,"Checking engine",10,MUTED)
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
            self.engine = find_engine()
            self.badge.configure(text="C engine",fg=MINT)
            result,self.values,self.chart = solve(i,self.mode,[v.get() for v in self.data[i]],self.engine)
            self.result = result
            draw(self.fig,i,self.mode,self.values,self.chart,result)
            self.canvas.draw()
        except (ValueError,ArithmeticError,OSError,subprocess.SubprocessError) as exc:
            if BUILD in str(exc) or isinstance(exc,(OSError,subprocess.SubprocessError)):
                self.badge.configure(text="Engine unavailable",fg=GOLD)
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
        if self.i in (1,2):
            entry=self.entries[0]
            tokens=entry.get().split(",")
            start=sum(len(t)+1 for t in tokens[:key])
            entry.focus_set()
            entry.selection_range(start,start+len(tokens[key]))
            entry.icursor(start+len(tokens[key]))
            draw(self.fig,self.i,self.mode,self.values,self.chart,self.result,key)
            self.canvas.draw_idle()
        elif key in self.entries:
            entry = self.entries[key]
            entry.focus_set()
            entry.selection_range(0,tk.END)
            draw(self.fig,self.i,self.mode,self.values,self.chart,self.result,key)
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
