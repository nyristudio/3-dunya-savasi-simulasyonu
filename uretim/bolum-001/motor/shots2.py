from fx import *
_a={}
def A(k,fn):
    if k not in _a: _a[k]=fn()
    return _a[k]
# ---- S4: uzaydan dunya, isiklar sonuyor (NASA gece isiklari, mavi bilye, bulut)
L0,L1,B0,B1=-45.,105.,-12.,84.; PD=24
def earth_tex():
    p=R+'npm/package/example/'; nt=cv2.imread(p+'img/earth-night.jpg').astype(np.float32)/255; bm=cv2.imread(p+'img/earth-blue-marble.jpg').astype(np.float32)/255
    cl=cv2.imread(p+'clouds/clouds.png',cv2.IMREAD_UNCHANGED); cl=(cl[:,:,3] if cl.ndim==3 and cl.shape[2]==4 else cv2.cvtColor(cl,cv2.COLOR_BGR2GRAY)).astype(np.float32)/255
    w=int((L1-L0)*PD); h=int((B1-B0)*PD)
    def reg(t):
        TH,TW=t.shape[:2]; X=((np.arange(w)+.5)/PD+L0+180)/360*TW-.5; Y=(90-(B1-(np.arange(h)+.5)/PD))/180*TH-.5; X,Y=np.meshgrid(X.astype(np.float32),Y.astype(np.float32)); return cv2.remap(t,X,Y,cv2.INTER_CUBIC)
    n=reg(nt); b=np.clip(reg(bm),0,1); c=np.clip(reg(cl),0,1)
    li=np.clip(n[:,:,2]*1.05-n[:,:,0]*.90-.012,0,1); li=np.clip(li/.42,0,1.4)
    r=np.random.default_rng(4); sp=r.random((h,w)).astype(np.float32); land0=((b.max(2)>.05)&~((b[:,:,0]>b[:,:,2]*1.35))).astype(np.float32)
    fine=(sp>.70).astype(np.float32)*(.5+1.6*r.random((h,w)).astype(np.float32)); fine=cv2.GaussianBlur(fine,(0,0),.5)*1.6
    road=np.abs(nsamp(noise(512,2.2,14),w,h,1.7,0,0)); road=np.clip(1-road*5,0,1)*.7
    core=1-np.exp(-1.5*li**1.05*(.18+1.15*fine+.45*road)); wide=cv2.GaussianBlur(li,(0,0),11); wide=np.clip(wide*11,0,1)
    pr=np.clip(wide*(.07+.26*(road>.15)),0,.34)*land0; pts=(r.random((h,w))<pr).astype(np.float32)*(.25+.9*r.random((h,w)).astype(np.float32)**2); pts=cv2.GaussianBlur(pts,(0,0),.6)*2.1
    L=core*1.75+pts*1.35
    lum=b@np.float32([.114,.587,.299]); sea=((b[:,:,0]>b[:,:,2]*1.35)&(lum<.28)).astype(np.float32); sea=cv2.GaussianBlur(sea,(0,0),1.5)
    land=b*np.float32([1.25,1.0,.78])*.20*(1-sea[:,:,None])+np.float32([.040,.022,.010])*sea[:,:,None]
    lon=np.linspace(L0,L1,w); lat=np.linspace(B1,B0,h); lo,la=np.meshgrid(lon.astype(np.float32),lat.astype(np.float32))
    d=np.hypot((lo-33)*.78,(la-39.2)*1.0); cell=cv2.resize(r.random((h//10,w//10)).astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST)
    tr=((lo>25.8)&(lo<44.8)&(la>35.8)&(la<42.2)).astype(np.float32); tr=cv2.GaussianBlur(tr,(0,0),8)
    off=1.55+1.25*(1-np.clip(d/46,0,1))+.22*(cell-.5); off=off*(1-tr)+(3.02+.42*cell)*tr   # sonme ani (sn, sahne ici)
    L=L*(1+1.1*tr)
    return land*1.35,L.astype(np.float32),c,off.astype(np.float32),cv2.GaussianBlur(L,(0,0),9).astype(np.float32),cell
def s_dunya(t,u,n):
    land,L,cl,off,Lb,cell=A('earth',earth_tex); RE=6371.
    k=eio(u/4.6); alt=lerp(6300,3300,k); la0,lo0=lerp(26,33.5,k),lerp(20,30,k); laT,loT=lerp(46.5,47.2,k),lerp(23,32,k); fov=math.radians(50)
    v=lambda la,lo,r: np.array([r*math.cos(math.radians(la))*math.cos(math.radians(lo)),r*math.cos(math.radians(la))*math.sin(math.radians(lo)),r*math.sin(math.radians(la))])
    C0=v(la0,lo0,RE+alt); T0=v(laT,loT,RE); f=T0-C0; f/=np.linalg.norm(f); upv=C0/np.linalg.norm(C0); rt=np.cross(f,upv); rt/=np.linalg.norm(rt); uu=np.cross(rt,f); ro=.05-.03*k; rt,uu=rt*math.cos(ro)+uu*math.sin(ro),uu*math.cos(ro)-rt*math.sin(ro)
    X,Y=_g2(); q=math.tan(fov/2)/(H/2); D=(f[None,None]+X[:,:,None]*q*rt-Y[:,:,None]*q*uu).astype(np.float32); D/=np.linalg.norm(D,axis=2,keepdims=True)
    b=(D@C0.astype(np.float32)); cc=float(C0@C0); disc=b*b-(cc-RE*RE); hit_=(disc>0)&(b<0); s=np.where(hit_,-b-np.sqrt(np.maximum(disc,0)),0); Pp=C0.astype(np.float32)+D*s[:,:,None]
    la=np.degrees(np.arcsin(np.clip(Pp[:,:,2]/RE,-1,1))); lo=np.degrees(np.arctan2(Pp[:,:,1],Pp[:,:,0])); mx=((lo-L0)*PD).astype(np.float32); my=((B1-la)*PD).astype(np.float32)
    rm=lambda T,i=cv2.INTER_LINEAR: cv2.remap(T,mx,my,i,borderMode=cv2.BORDER_CONSTANT)
    on=1/(1+np.exp((u-off)*34)); fl=np.where(np.abs(u-off)<.13,.55+.45*np.sin(u*95+cell*40),1); on=(on*fl).astype(np.float32)
    lt=rm(L*on,cv2.INTER_LINEAR); lb=rm(Lb*on); cd=cv2.remap(cl,mx+u*2.5,my,cv2.INTER_LINEAR); gl=rm(land,cv2.INTER_CUBIC)
    nrm=Pp/RE; mu=np.abs((nrm*D).sum(2)); im=gl*(1-.75*cd[:,:,None])+cd[:,:,None]*np.float32([.115,.085,.062])*.9
    im+=(lt*(1-.72*cd))[:,:,None]*np.float32([.40,.80,1.22])*1.25+(np.maximum(lt-.55,0))[:,:,None]*np.float32([.9,.8,.5])*.7+(lb*(.35+1.3*cd))[:,:,None]*np.float32([.10,.34,.78])*.5
    hz=np.clip(1-mu,0,1)**3.2; im+=hz[:,:,None]*np.float32([.62,.34,.13])*.85
    m=hit_.astype(np.float32); m=cv2.GaussianBlur(m,(0,0),1.1)[:,:,None]; dmin=np.sqrt(np.maximum(cc-b*b,0))-RE; g=np.exp(-np.maximum(dmin,0)/62); g2=np.exp(-((dmin-95)/16)**2)
    sky=(g[:,:,None]*np.float32([1.05,.62,.26])*1.15+g2[:,:,None]*np.float32([.10,.30,.10])*.55)*(b<0)[:,:,None]
    st=A('stars',_stars); im=im*m+(sky+st*(1-np.clip(g*1.5,0,1))[:,:,None])*(1-m)
    im*=ss(0,.35,u)*(1-ss(3.46,3.68,u))
    return finish(im.astype(np.float32),n,'teal',sat=1.05,con=.25,bloom=.6,thr=.42,vig=.6,grain=.05)
@functools.lru_cache(None)
def _g2(): X,Y=np.meshgrid(np.arange(W,dtype=np.float32)-W/2+.5,np.arange(H,dtype=np.float32)-H/2+.5); return X,Y
def _stars():
    r=np.random.default_rng(8); im=np.zeros((H,W,3),np.float32); q=[]
    for i in range(420): b=.12+1.1*r.random()**5; q.append((r.random()*W,r.random()*H*.45,0,0,.75+.5*r.random(),b*(.9+.3*r.random()),b,b*(.8+.3*r.random())))
    streaks(im,q); return im
