import json,numpy as np,sys,os; sys.path.insert(0,'/home/claude/ww3/engine')
from mapdata import load,merc
def clip(p,x0,x1,y0,y1): # Sutherland-Hodgman dikdortgen
    for ax,lim,sg in ((0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)):
        if len(p)<3: return p
        q=np.roll(p,-1,0); ins=(p[:,ax]-lim)*sg>=0; inq=np.roll(ins,-1); cr=ins!=inq; t=np.where(cr,(lim-p[:,ax])/np.where(cr,q[:,ax]-p[:,ax],1),0)[:,None]; I=p+(q-p)*t
        k=np.empty((2*len(p),2)); m=np.zeros(2*len(p),bool); k[0::2]=p; m[0::2]=ins; k[1::2]=I; m[1::2]=cr; p=k[m]
    return p
def build():
    L0,L1,A0,A1=0.,64.,22.,62.; out=[]
    for typ,area,ll in load(L0,L1,A0,A1,.03):
        if typ!=1: continue
        c=ll.mean(0)
        if area<40 and not (18<c[0]<46 and 32<c[1]<49): continue
        p=clip(ll,L0,L1,A0,A1)
        if len(p)>3: out.append(np.stack([p[:,0],merc(p[:,1])],1))
    T=json.load(open('/home/claude/ww3/npm/wa/package/countries-10m.json')); sc=np.array(T['transform']['scale']); tr=np.array(T['transform']['translate'])
    arcs=[np.cumsum(np.array(a),0)*sc+tr for a in T['arcs']]
    def ring(r): return np.concatenate([(arcs[i] if i>=0 else arcs[~i][::-1])[(0 if j==0 else 1):] for j,i in enumerate(r)])
    g=[c for c in T['objects']['countries']['geometries'] if c.get('id')=='792'][0]; pol=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]
    tk=[ring(q[0]) for q in pol]; tk=[np.stack([p[:,0],merc(p[:,1])],1) for p in tk]
    return out,tk
if __name__=='__main__':
    o,t=build(); print(len(o),sum(map(len,o)),len(t),[len(x) for x in t][:6]); np.savez('/home/claude/ww3/assets/geo.npz',land=np.concatenate(o),ln=[len(x) for x in o],tk=np.concatenate(t),tn=[len(x) for x in t])
