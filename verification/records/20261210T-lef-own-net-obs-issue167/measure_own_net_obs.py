import sys
from pathlib import Path
import klayout.db as db
sys.path.insert(0, sys.argv[1])
import write_lef as w
tot=0; rows=[]
for p in sorted(Path(sys.argv[2]).glob("*.gds")):
    name,b,labels,m1,m2,v1,_l = w.read_cell(p)
    lef = w.macro(p)[1]
    obs={"M1":db.Region(),"M2":db.Region()}; layer=None; inobs=False
    for line in lef.splitlines():
        s=line.strip()
        if s=="OBS": inobs=True
        elif inobs and s.startswith("LAYER"): layer=s.split()[1]
        elif inobs and s.startswith("RECT"):
            a=[round(float(x)*1000)*4 for x in s.split()[1:5]]
            obs[layer].insert(db.Box(*a))
    for pin in sorted({t for t,_,_ in labels}):
        seeds=db.Region()
        for t,x,y in labels:
            if t==pin: seeds.insert(db.Box(x,y,x,y).enlarged(1,1))
        c1=m1.merged().interacting(seeds); c2=db.Region()
        while True:
            n2=m2.interacting(v1.interacting(c1))-c2
            n1=m1.interacting(v1.interacting(n2))-c1
            if n2.is_empty() and n1.is_empty(): break
            c2+=n2; c1+=n1
        for L,c in (("M1",c1),("M2",c2)):
            a=(c&obs[L]).area()/16
            if a>0: rows.append((name,pin,L,a)); tot+=1
for r in rows: print(*r)
print("CASES",tot,"VDD/VSS:",sum(1 for r in rows if r[1] in("VDD","VSS")))
