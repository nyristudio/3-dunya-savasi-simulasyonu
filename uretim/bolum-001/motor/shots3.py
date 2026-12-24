from fx import *
from fx import _grid
from mapdata import merc
from geo import clip
_a={}
def A(k,fn):
    if k not in _a: _a[k]=fn()
    return _a[k]
M=lambda lo,la: np.array([lo,float(merc(la))])
class Geo:
    def __init__(s):
        z=np.load(R+'assets/geo.npz'); s.l=np.split(z['land'],np.cumsum(z['ln'])[:-1]); s.t=np.split(z['tk'],np.cumsum(z['tn'])[:-1]); s.bb=[(p.min(0),p.max(0)) for p in s.l]
        def dec(p,e):
            q=np.round(p/e).astype(np.int64); k=np.ones(len(p),bool); k[1:]=(q[1:]!=q[:-1]).any(1); return p[k]
        s.lod={e:[dec(p,e) for p in s.l] for e in (.014,.004,.0006)}; s.tl={e:[dec(p,e) for p in s.t] for e in (.014,.004,.0006)}
class Cam:
    def __init__(s,cx,cy,wid,tilt,rot=0.,yo=0.):
        s.f=H*1.15; d=s.f*wid/W; s.d=d; ct,st=math.cos(tilt),math.sin(tilt); cr,sr=math.cos(rot),math.sin(rot)
        # dunya: x dogu, y kuzey, z yukari. kamera hedefe bakar
        fw=np.array([sr*st,cr*st,-ct]); rt=np.array([cr,-sr,0.]); up_=np.cross(rt,fw); s.C=np.array([cx,cy,0.])-fw*d; s.R=np.stack([rt,-up_,fw]); s.yo=yo
    def pr(s,p,z=0.):
        p=np.asarray(p,np.float64); q=np.concatenate([p,np.full(p.shape[:-1]+(1,),z)],-1)-s.C; c=q@s.R.T; w=np.maximum(c[...,2:],1e-4*s.d); return np.concatenate([c[...,:1]/w*s.f+W/2,c[...,1:2]/w*s.f+H/2+s.yo],-1),c[...,2]
    def inv(s,X,Y):
        D=np.stack([(X-W/2)/s.f,(Y-H/2-s.yo)/s.f,np.ones_like(X)],-1)@s.R; k=-s.C[2]/np.minimum(D[...,2],-1e-3); return s.C[0]+D[...,0]*k,s.C[1]+D[...,1]*k
def poly(img,cam,ps,val,bb=None,lim=None):
    L=[]
    for i,p in enumerate(ps):
        if bb is not None and (bb[i][1][0]<lim[0] or bb[i][0][0]>lim[1] or bb[i][1][1]<lim[2] or bb[i][0][1]>lim[3]): continue
        if len(p)<3: continue
        if lim is not None and (p[:,0].min()<lim[0] or p[:,0].max()>lim[1] or p[:,1].min()<lim[2] or p[:,1].max()>lim[3]):
            p=clip(p,lim[0],lim[1],lim[2],lim[3])
            if len(p)<3: continue
        q,z=cam.pr(p); 
        if (z<=.02*cam.d).all(): continue
        q=q[z>.02*cam.d]; q=np.clip(q,-60000,60000); L.append(np.round(q*16).astype(np.int32))
    if L: cv2.fillPoly(img,L,val,cv2.LINE_AA,4)
    return L
def glowline(l,pts,col,w=2,a=1.):
    q=np.round(np.asarray(pts)*16).astype(np.int32).reshape(-1,1,2); cv2.polylines(l,[q],False,[float(c*a) for c in col],w,cv2.LINE_AA,4)
def bez(a,b,c,n=60): t=np.linspace(0,1,n)[:,None]; return (1-t)**2*a+2*t*(1-t)*b+t*t*c
RED=np.float32([.10,.16,1.0]); BLU=np.float32([1.0,.62,.16]); AMB=np.float32([.12,.62,1.25])
IST=M(29.10,41.13)
NF=[(33.6,44.35),(34.9,44.6),(36.4,44.4),(32.4,45.0),(37.6,43.9),(35.6,43.6),(33.0,43.55)]; WF=[(24.6,35.7),(25.8,35.3),(23.3,36.2),(26.9,34.6),(24.9,34.5),(22.2,35.2),(25.3,36.5)]
def s_harita(t,u,n):
    g=A('geo',Geo); k=eio((u-2.0)/4.35); k2=eio((u-4.2)/2.35)
    wid=math.exp(lerp(math.log(19.5),math.log(11.5),eio(u/4.6))+lerp(0,math.log(.62/11.5),k2)); cx=lerp(lerp(30.3,29.3,eio(u/4.4)),29.105,ss(.0,.6,k2)); cy=lerp(float(merc(40.35)),float(merc(41.125)),ss(.0,.75,k2)); tilt=lerp(lerp(.30,.56,eio(u/4)),.42,k2); rot=lerp(-.10,.06,eio(u/5))+.10*k2
    sx,sy,_=shake(t,5,.6,4); cam=Cam(cx,cy,wid,tilt,rot,yo=-70+sy); qx,qy=cam.inv(np.float64([-90,W+90,-90,W+90]),np.float64([-90,-90,H+90,H+90])); lim=(qx.min(),qx.max(),qy.min(),qy.max()); e=.014 if wid>7 else .004 if wid>1.6 else .0006
    ld=np.zeros((H,W),np.uint8); poly(ld,cam,g.lod[e],255,g.bb,lim); tk=np.zeros((H,W),np.uint8); poly(tk,cam,g.tl[e],255,None,lim)
    lf=ld.astype(np.float32)/255; tf=np.minimum(tk.astype(np.float32)/255,lf); tf=np.maximum(tf,lf*ss(.45,.75,k2)); s2=cv2.resize(ld,(W//2,H//2),interpolation=cv2.INTER_AREA); dt=up(cv2.distanceTransform((s2<128).astype(np.uint8),cv2.DIST_L2,5)*2); di=up(cv2.distanceTransform((s2>=128).astype(np.uint8),cv2.DIST_L2,5)*2)
    X,Y=_grid(W//4,H//4); lo,la=cam.inv(X*4+2,Y*4+2); lo=lo.astype(np.float32); la=la.astype(np.float32); sc=512/ (wid*1.3); tx=cv2.remap(noise(512,2.6,31),((lo*sc)%512).astype(np.float32),((la*sc)%512).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); tx=up(tx); LO,LA=up(lo),up(la)
    im=np.zeros((H,W,3),np.float32); sea=1-lf
    im+=(sea*(.020+.05*np.exp(-dt/26)))[:,:,None]*np.float32([1.5,1.05,.55]); 
    for r,am in ((13,.16),(27,.10),(45,.06),(68,.035)): im+=(sea*np.exp(-((dt-r)/1.3)**2)*am)[:,:,None]*np.float32([1.2,1.0,.5])
    ln=lf*(.060+.018*tx+.035*np.exp(-di/20)); im+=ln[:,:,None]*np.float32([1.15,1.02,.82]); im+=(tf*(.085+.030*tx+.12*np.exp(-di/34)))[:,:,None]*np.float32([.16,.20,1.0])*ss(.2,1.2,u)
    ed=cv2.morphologyEx(ld,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype(np.float32)/255; im+=ed[:,:,None]*np.float32([.85,.72,.40])*.55+(ed*tf)[:,:,None]*np.float32([.05,.15,.9])*.8
    te=cv2.morphologyEx(tk,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype(np.float32)/255; im+=(te*lf)[:,:,None]*np.float32([.10,.16,.95])*.7*(1-ss(.35,.65,k2))
    st=5. if wid>9 else 2. if wid>3 else .5 if wid>1.2 else .1; gx=np.abs(((LO/st+.5)%1)-.5)*st; gy=np.abs(((LA/st+.5)%1)-.5)*st; px=wid/W; im+=(np.clip(1.3-np.minimum(gx,gy)/px*.8,0,1)*.030)[:,:,None]*np.float32([1.,.9,.6])
    # taraflarin rengi
    an=ss(0,.35,u)*(1-.55*ss(2.2,3.4,u)); ab=ss(.62,.95,u)*(1-.55*ss(2.2,3.4,u)); pu=.8+.2*math.sin(t*9)
    dn=np.clip((LA-float(merc(43.6))+ .10*tx)/5,0,1)*an; dw=np.clip(((27.2-LO)*.8+(float(merc(37.4))-LA)*.9+.10*tx)/6,0,1)*ab; im+=(dn**.8*.34*pu)[:,:,None]*RED*1.0+(dw**.8*.30*pu)[:,:,None]*BLU
    g1=np.zeros((H,W,3),np.float32)
    # suclama: karsilikli yaylar
    for j in range(9):
        t0=1.0+j*.115; q=(u-t0)/.85
        if 0<q<1.5:
            fr=NF[j%7]; to=WF[(j*3)%7]; 
            if j%2: fr,to=to,fr
            a,b=M(*fr),M(*to); P3=[]; tt_=np.linspace(max(0,q-.35),min(1,q),26)
            for w_ in tt_: p=a+(b-a)*w_; s_,_z=cam.pr(p,z=math.sin(math.pi*w_)*2.6); P3.append(s_)
            P3=np.array(P3); c=RED if j%2==0 else BLU; al=1-ss(1.,1.4,q)
            for i in range(25): glowline(g1,P3[i:i+2],c*1.3,3 if i>18 else 2,al*(i/25)**1.5)
            if q<=1: cv2.circle(g1,tuple(int(v) for v in P3[-1]),5,[float(v*2.2) for v in c],-1,cv2.LINE_AA)
    # donanmalar
    mv=eio((u-2.25)/2.9)
    if u>2.0:
        fa=ss(2.0,2.5,u); 
        rN=bez(M(34.8,44.3),M(31.3,43.4),M(29.18,41.33)); rW=np.concatenate([bez(M(24.6,35.3),M(24.2,38.4),M(26.02,39.93),40),np.array([M(26.35,40.13),M(26.62,40.33),M(27.3,40.62),M(28.2,40.82),M(28.92,40.93)])])
        for rt,c in ((rN,RED),(rW,BLU)):
            s_,_=cam.pr(rt); s_=np.clip(s_,-3000,5000); L=np.r_[0,np.cumsum(np.hypot(*np.diff(s_,axis=0).T))]; N_=int(L[-1]/16); q=np.linspace(0,L[-1],max(N_,2)); X_=np.interp(q,L,s_[:,0]); Y_=np.interp(q,L,s_[:,1]); ph=(t*3)%2
            lim_=ss(2.1,3.3,u)*len(q)
            for i in range(0,len(q)-1):
                if i<lim_ and (i+int(ph))%2==0: glowline(g1,[[X_[i],Y_[i]],[X_[i+1],Y_[i+1]]],c,2,.55*fa)
        for fl,c,rt,end in ((NF,RED,rN,M(29.24,41.42)),(WF,BLU,rW[:40],M(25.85,39.80))):
            for i,(a_,b_) in enumerate(fl):
                p0=M(a_,b_); mid=rt[len(rt)//2]; off=(p0-M(*fl[0]))*.16; p1=end+off*np.array([1.,1.]); w_=clamp(mv*1.06-i*.012); p=(1-w_)**2*p0+2*w_*(1-w_)*(mid+off*2)+w_*w_*p1; w2=min(1,w_+.02); p2=(1-w2)**2*p0+2*w2*(1-w2)*(mid+off*2)+w2*w2*p1
                s0,_=cam.pr(p); s1_,_=cam.pr(p2+(p1-p0)*1e-4); d=s1_-s0; d=d/(np.hypot(*d)+1e-6); nn=np.array([-d[1],d[0]]); sz=15 if wid>2 else 20
                tri=np.array([s0+d*sz*1.25,s0+nn*sz*.55-d*sz*.8,s0-d*sz*.35,s0-nn*sz*.55-d*sz*.8])
                if abs(s0[0])<4000 and abs(s0[1])<5000: cv2.fillPoly(g1,[np.round(tri*16).astype(np.int32)],[float(v*1.35*fa) for v in c],cv2.LINE_AA,4); glowline(g1,[s0-d*sz*1.1,s0-d*sz*(1.2+3.2*(1-w_))],c,2,.5*fa)
    # bogaz hedefi
    ip,_=cam.pr(IST); ia=ss(2.6,3.2,u)
    for j in range(3):
        q=((t*.75+j/3)%1.); cv2.circle(g1,(int(ip[0]),int(ip[1])),int(10+q*130),[float(v*(1-q)**2*.8*ia) for v in AMB],2,cv2.LINE_AA)
    if k2>.3: # bogaz sulari kehribar
        w3=np.exp(-((LO-(29.075+ (LA-float(merc(41.12)))*.30))/.055)**2)*np.exp(-((LA-float(merc(41.12)))/.135)**2); im+=(sea*w3*ss(.3,.9,k2)*(.55+.2*math.sin(t*14)))[:,:,None]*AMB*1.1
    im+=g1+cv2.resize(cv2.GaussianBlur(cv2.resize(g1,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),5),(W,H))*1.7
    # alan derinligi
    bl=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),4),(W,H)); yy=np.abs(np.linspace(-1,1,H)+.08); mb=(np.clip((yy-.52)/.45,0,1)**1.4).astype(np.float32)[:,None,None]; im=im*(1-mb)+bl*mb
    im*=ss(0,.30,u); fl=ss(6.62,6.85,u); im=im+np.float32([.5,.8,1.2])*fl**2*1.5
    c_={'n':cam.pr(M(33.9,46.3))[0],'w':cam.pr(M(22.9,37.6))[0],'i':ip}; _a['hl']=(c_,u,k2)
    return finish(im,n,'cold',sat=1.06,con=.18,bloom=.6,thr=.35,vig=.7,grain=.05,streak=.35)
def s_harita_ui(fr,t,u,n):
    c,_,k2=_a['hl']; a=ss(.05,.3,u)*(1-ss(3.9,4.5,u)); b=ss(.62,.85,u)*(1-ss(3.9,4.5,u))
    x,y=c['n']; put(fr,'KUZEY',clamp(x,250,830),clamp(y,360,760)-50,'big',118,(255,86,66),a,'c',6,14,.75); x,y=c['w']; put(fr,'BATI',clamp(x,230,830),clamp(y,900,1240)-50,'big',118,(96,178,255),b,'c',6,14,.75)
    q=ss(5.2,5.55,u)*(1-ss(6.6,6.8,u))
    if q>0:
        x,y=c['i']; s=lerp(330,235,eo((u-5.2)/.5))
        for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1)):
            X,Y=x+dx*s,y+dy*s*1.25; rect(fr,X if dx<0 else X-54,Y-2,54,4,(255,176,64),q); rect(fr,X-2,Y if dy<0 else Y-54,4,54,(255,176,64),q)
        put(fr,'İSTANBUL BOĞAZI',540,clamp(y+s*1.25+26,300,1290),'big',92,(255,214,150),q,'c',3,12,.85); put(fr,"41°07'K  29°04'D",540,clamp(y-s*1.25-62,290,1200),'mono',34,(255,190,96),q,'c',1,8,.8)
