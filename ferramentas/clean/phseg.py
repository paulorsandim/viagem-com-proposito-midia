# Segmenta o resultado do GCC-PHAT. Uso: phseg.py ph.json END SPD R0  -> segs no tempo do corte (rápido)
import sys,json,numpy as np
SR=4000; W=int(2.0*SR)
out=json.load(open(sys.argv[1])); END=float(sys.argv[2]); SPD=float(sys.argv[3]); R0=float(sys.argv[4]); TH=float(sys.argv[5]) if len(sys.argv)>5 else 21
good=[(a+W//2,o) for a,o,sc in out if o is not None and sc>=TH]
runs=[]
for c,o in good:
    if runs and abs(runs[-1]['o']-o)<=0.08*SR and c-runs[-1]['c1']<=3*SR:
        r=runs[-1]; r['c1']=c; r['os'].append(o); r['o']=float(np.median(r['os']))
    else: runs.append(dict(c0=c,c1=c,o=o,os=[o]))
MINW=int(sys.argv[6]) if len(sys.argv)>6 else 3
runs=[r for r in runs if len(r['os'])>=MINW]
# junta runs com mesmo offset separados por lixo
m=[]
for r in runs:
    if m and abs(m[-1]['o']-r['o'])<=0.08*SR: m[-1]['c1']=r['c1']; m[-1]['os']+=r['os']; m[-1]['o']=float(np.median(m[-1]['os']))
    else: m.append(r)
segs=[]
for i,r in enumerate(m):
    s=0 if i==0 else (m[i-1]['c1']+r['c0'])//2
    e=END*SPD*SR if i==len(m)-1 else (r['c1']+m[i+1]['c0'])//2
    segs.append([s/SR/SPD, e/SR/SPD, (s+r['o'])/SR+R0])
print(json.dumps(segs))
