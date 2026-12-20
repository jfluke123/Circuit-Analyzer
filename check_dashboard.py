"""Smoke tests for the compiled dashboard. Run python check_dashboard.py."""
import math
from dashboard_c import find_engine, solve

def check(engine):
    cases = [
        (0,"Voltage",[0,.012,1000],[12,.012,1000,.144]),
        (0,"Current",[12,0,1000],[.012,12,1000,.144]),
        (0,"Resistance",[12,.012,0],[1000,12,.012,.144]),
        (1,"",["100,220,330"],[650,3]),
        (2,"",["100,220,330"],[56.8965517241,3]),
        (3,"",[12,1000,2000],[8,4,.004]),
        (4,"",[.03,1000,2000],[.02,.01,20]),
        (5,"R",[100],[100,0,100,0]),
        (5,"L",[0,10,0,1000],[62.83185307,90]),
        (5,"C",[0,0,1,1000],[159.15494309,-90]),
        (5,"RLC",[100,10,1,1000],[138.84573336]),
        (8,"",[10,10,1],[1591.54943092,10,159.15494309])]
    for i,part in ((6,.1),(7,100)):
        for mode,phase in (("Low-pass",-45),("High-pass",45)):
            cases.append((i,mode,[1000,part,1591.5494309189535],[1591.54943092,-3.01029995664,phase]))
    for i,mode,raw,expected in cases:
        result,_,chart=solve(i,mode,list(map(str,raw)),engine)
        for (_,value,_),target in zip(result,expected):
            if not math.isclose(value,target,rel_tol=1e-8,abs_tol=1e-10):
                raise AssertionError((i,mode,value,target))
        if i==8:
            assert math.isclose(result[4][1]-result[3][1],result[2][1])
            assert abs(chart[250][1])<1e-9
        if i in (6,7):
            assert len(chart[1])==401
            assert (chart[1][0][1]<chart[1][-1][1]) == (mode=="High-pass")
    print(f"PASS: {len(cases)} cases across all 9 tools")
if __name__=="__main__":
    check(find_engine())
