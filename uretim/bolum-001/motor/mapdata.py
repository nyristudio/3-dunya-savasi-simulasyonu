# GSHHS tam cozunurluk kiyi cizgisi -> bolge poligonlari (Web Mercator)
import numpy as np,os
P='/usr/local/lib/python3.13/dist-packages/mpl_toolkits/basemap_data/'
def load(lon0,lon1,lat0,lat1,minarea=0.05):
    out=[]
    dat=open(P+'gshhs_f.dat','rb')
    for line in open(P+'gshhsmeta_f.dat'):
        L=line.split(); typ=int(L[0]); area=float(L[1]); npts=int(L[2]); s=float(L[3]); n=float(L[4]); off=int(L[5]); nb=int(L[6])
        if n<lat0 or s>lat1: continue
        if typ>2 or area<minarea: continue
        dat.seek(off); b=np.frombuffer(dat.read(nb),'<f4').reshape(-1,2)
        lo=b[:,0]; la=b[:,1]
        if lo.max()<lon0 or lo.min()>lon1:
            lo=lo-360*(lo>180)
            if lo.max()<lon0 or lo.min()>lon1: continue
        out.append((typ,area,np.stack([lo,la],1).astype(np.float64)))
    return out
def merc(la): return np.degrees(np.log(np.tan(np.pi/4+np.radians(la)/2)))
if __name__=='__main__':
    print(open(P+'gshhsmeta_f.dat').readline())
    r=load(18,44,33,48); print(len(r),[ (t,round(a),len(p)) for t,a,p in r[:6]])
