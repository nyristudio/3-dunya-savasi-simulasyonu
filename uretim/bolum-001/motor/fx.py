import numpy as np,cv2,ctypes as C,os,math,functools
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/ww3/'; W,H,FPS=1080,1920,24
cv2.setNumThreads(int(os.environ.get('CVT','1')))
_p=C.CDLL(R+'engine/par.so'); _f=C.CDLL(R+'engine/fin.so'); fp=C.POINTER(C.c_float); F=C.c_float; I=C.c_int
def P(a): return a.ctypes.data_as(fp)
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def ss(a,b,x): x=clamp((x-a)/(b-a)); return x*x*(3-2*x)
def lin(a,b,x): return clamp((x-a)/(b-a))
def eio(x): x=clamp(x); return x*x*x*(x*(6*x-15)+10)
def eo(x,p=3): return 1-(1-clamp(x))**p
def lerp(a,b,t): return a+(b-a)*t
# ---------- tileable noise
def _noise(n,beta,seed):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(n); fx,fy=np.meshgrid(f,f); k=np.hypot(fx,fy); k[0,0]=1
    s=np.fft.fft2(r.standard_normal((n,n)))*k**(-beta/2); s[0,0]=0; x=np.fft.ifft2(s).real; x=(x-x.mean())/x.std(); return x.astype(np.float32)
@functools.lru_cache(None)
def noise(n=512,beta=3.2,seed=1): return _noise(n,beta,seed)
def nsamp(tex,w,h,sc,dx,dy,sy=1.):
    n=tex.shape[0]; M=np.float32([[sc,0,dx%n],[0,sc*sy,dy%n]]); return cv2.warpAffine(tex,M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
def fog(t,w,h,sc=1.,vx=8,vy=0,seed=3,lo=-.6,hi=1.6):
    a=nsamp(noise(512,3.4,seed),w,h,sc,t*vx,t*vy); b=nsamp(noise(512,3.0,seed+9),w,h,sc*1.9,-t*vx*.55+100,t*vy*.7+33)
    x=(a+.55*b-lo)/(hi-lo); return np.clip(x,0,1)
# ---------- camera shake (smooth 1/f)
def shake(t,amp=1.,f=1.,seed=0):
    s=lambda k,p: math.sin(2*math.pi*f*k*t+p+seed*1.7)
    x=.6*s(.37,.3)+.35*s(.91,1.9)+.18*s(2.1,.7)+.08*s(4.7,2.2); y=.6*s(.31,2.3)+.35*s(1.03,.4)+.18*s(2.4,1.1)+.08*s(5.3,.2); r=.6*s(.27,1.1)+.3*s(.83,2.9)
    return x*amp,y*amp,r*amp*.00035
def hit(t,t0,amp=30,dec=7,f=11): # darbe sarsintisi
    if t<t0: return 0,0,0
    u=t-t0; e=math.exp(-u*dec)*amp; return e*math.sin(2*math.pi*f*u+.4),e*math.sin(2*math.pi*f*1.27*u+1.3),e*.0004*math.sin(2*math.pi*f*.8*u)
# ---------- 2.5D plate
class Plate:
    def __init__(s,name,gain=1.):
        s.u=cv2.imread(R+f'assets/{name}_u.png'); s.b=cv2.imread(R+f'assets/{name}_b.png'); z=np.load(R+f'assets/{name}_d.npz'); s.d=np.ascontiguousarray(z['d'].astype(np.float32)); s.db=np.ascontiguousarray(z['b'].astype(np.float32)); s.h,s.w=s.d.shape
    def render(s,zoom=1.,cx=.5,cy=.5,rot=0.,sx=0,sy=0,ox=0,oy=0,z=0.,f=.3,thick=.12,warp=None,w=W,h=H):
        """zoom=1: kaynak genisligi = kare genisligi. ox,oy: kaynak px cinsinden paralaks; z: ileri hareket"""
        sc=s.w/w/zoom; mx=np.empty((h,w),np.float32); my=mx.copy(); ly=mx.copy(); dp=mx.copy()
        md=abs(ox)+abs(oy)+abs(z)*s.h*.5/zoom; steps=int(clamp(md/1.6+6,10,72))
        _p.parallax(P(s.d),P(s.db),I(s.w),I(s.h),I(w),I(h),F(sc),F(rot),F(cx*s.w),F(cy*s.h),F(sx),F(sy),F(ox),F(oy),F(z),F(f),I(steps),F(thick),P(mx),P(my),P(ly),P(dp))
        itp=cv2.INTER_LANCZOS4 if zoom>1.15 else cv2.INTER_CUBIC
        if warp is not None: # akan su: iki fazli akis, capraz gecis (doku bozulmaz)
            dx,dy,ex,ey,w2=warp(mx,my,dp); c=cv2.addWeighted(cv2.remap(s.u,mx+dx,my+dy,itp,borderMode=cv2.BORDER_REFLECT),1-w2,cv2.remap(s.u,mx+ex,my+ey,itp,borderMode=cv2.BORDER_REFLECT),w2,0)
        else: c=cv2.remap(s.u,mx,my,itp,borderMode=cv2.BORDER_REFLECT)
        if ly.max()>0:
            b=cv2.remap(s.b,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); m=cv2.GaussianBlur(ly,(0,0),1.0)[:,:,None]; c=(c*(1-m)+b*m)
        s.mx,s.my=mx,my
        return c.astype(np.float32)/255,dp
# ---------- video plate with flow interpolation
class Clip:
    def __init__(s,name):
        cap=cv2.VideoCapture(R+f'assets/{name}.mp4'); s.f=[]
        while True:
            ok,x=cap.read()
            if not ok: break
            s.f.append(x)
        s.n=len(s.f); s.dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.c={}
    def at(s,fr):
        fr=clamp(fr,0,s.n-1); i=int(fr); a=fr-i
        if a<.04 or i>=s.n-1: return s.f[i]
        if a>.96: return s.f[i+1]
        A,B=s.f[i],s.f[i+1]
        if i not in s.c:
            q=.5; g=[cv2.cvtColor(cv2.resize(x,None,fx=q,fy=q,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in (A,B)]
            f01=s.dis.calc(g[0],g[1],None); f10=s.dis.calc(g[1],g[0],None); s.c={i:[cv2.resize(cv2.GaussianBlur(f,(0,0),1.5),(A.shape[1],A.shape[0]))/q for f in (f01,f10)]}
        f01,f10=s.c[i]; h,w=A.shape[:2]; X,Y=_grid(w,h)
        a0=cv2.remap(A,X-a*f01[:,:,0],Y-a*f01[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); b0=cv2.remap(B,X-(1-a)*f10[:,:,0],Y-(1-a)*f10[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        w0=cv2.addWeighted(a0,1-a,b0,a,0); pl=cv2.addWeighted(A,1-a,B,a,0) # tutarsiz bolgede duz karisim
        e=cv2.GaussianBlur(cv2.absdiff(a0,b0).max(2).astype(np.float32),(0,0),3); m=np.clip((e-22)/40,0,1)[:,:,None]; return (w0*(1-m)+pl*m).astype(np.uint8)
    def render(s,fr,zoom=1.,cx=.5,cy=.5,rot=0,sx=0,sy=0,sharp=.35):
        x=s.at(fr); h,w=x.shape[:2]; k=w/W/zoom; c,q=math.cos(rot)*k,math.sin(rot)*k
        M=np.float32([[c,-q,cx*w-c*(W/2-sx)+q*(H/2-sy)],[q,c,cy*h-q*(W/2-sx)-c*(H/2-sy)]]); y=cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
        if sharp: y=cv2.addWeighted(y,1+sharp,cv2.GaussianBlur(y,(0,0),1.8),-sharp,0)
        return y.astype(np.float32)/255
@functools.lru_cache(None)
def _grid(w,h): X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); return X,Y
# ---------- finish
_y,_x=np.mgrid[0:H,0:W].astype(np.float32); _r=np.hypot((_x-W/2)/(W*.72),(_y-H*.47)/(H*.62))
def vigm(a): return (1-a*np.clip((_r-.35)/.95,0,1)**1.7).astype(np.float32)
_v={}
_g=[(np.clip(cv2.GaussianBlur(_noise(720,0.,50+i),(0,0),.75)*62,-127,127)).astype(np.int8) for i in range(5)]
G={'teal':([1.10,1.02,.90],[.93,1.0,1.06]),'cold':([1.14,1.03,.88],[1.06,1.01,.95]),'warm':([1.02,.99,.98],[.86,.99,1.09]),'neutral':([1.04,1.,.96],[.97,1.,1.02]),'red':([1.0,.95,1.05],[.9,.95,1.08])}
def finish(im,n,grade='teal',sat=1.05,con=.22,expo=1.,bloom=.35,thr=.55,vig=.55,grain=.055,streak=0.):
    im=np.ascontiguousarray(im.astype(np.float32)); s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=np.maximum(s-thr,0)*1.6
    b=cv2.GaussianBlur(hi,(0,0),6)*.55+cv2.GaussianBlur(hi,(0,0),22)*.6+cv2.GaussianBlur(hi,(0,0),3)*np.float32([.05,.12,.5])
    if streak: b+=cv2.GaussianBlur(np.maximum(s-.8,0),(0,0),sigmaX=60,sigmaY=.9)*np.float32([1.5,.9,.5])*streak
    b=np.ascontiguousarray(b.astype(np.float32)); v=_v.setdefault(vig,vigm(vig)); sh,hh=G[grade]; t=np.float32(sh+hh); g=_g[n%5]; o=np.empty((H,W,3),np.uint8); r=np.random.default_rng(n*7+1)
    _f.finish(P(im),P(b),I(W),I(H),I(W//4),I(H//4),F(bloom),P(t),F(sat),F(con),F(expo),P(v),g.ctypes.data_as(C.POINTER(C.c_int8)),I(720),I(int(r.integers(720))),I(int(r.integers(720))),F(grain),o.ctypes.data_as(C.POINTER(C.c_uint8))); return o
def streaks(im,p): p=np.ascontiguousarray(np.float32(p)); _p.streaks(P(im),I(im.shape[1]),I(im.shape[0]),I(len(p)),P(p)) if len(p) else None
def add(im,x,a=1.): return cv2.scaleAdd(x.astype(np.float32),a,im)
def up(x,i=cv2.INTER_LINEAR): return cv2.resize(x,(W,H),interpolation=i)
# parcaciklar: durumsuz (zamana gore)
def embers(im,t,n=70,seed=1,col=(.12,.45,1.2),speed=1.,area=(0,W,0,H),up_=1.,size=1.):
    r=np.random.default_rng(seed); q=[]
    ph=r.random(n); x0=r.random(n); sp=.10+.22*r.random(n); sw=r.random(n)*6.28; sz=1.0+2.6*r.random(n)**3; dep=.5+r.random(n)
    for i in range(n):
        u=(ph[i]+t*sp[i]*speed)%1.; k=int(ph[i]+t*sp[i]*speed); xx=(x0[i]+k*.377)%1.
        x=area[0]+(area[1]-area[0])*xx+60*math.sin(t*1.3*dep[i]+sw[i])+90*u*math.sin(sw[i]); y=(area[3]-(area[3]-area[2])*u) if up_>0 else area[2]+(area[3]-area[2])*u
        e=math.sin(math.pi*u)**.6*(.55+.45*math.sin(t*17*dep[i]+sw[i]*3)); v=(area[3]-area[2])*sp[i]*speed/FPS*.6; b=2.2*e*dep[i]
        q.append((x,y,6*math.sin(sw[i]+t),-v*up_,sz[i]*size,col[0]*b,col[1]*b,col[2]*b))
    streaks(im,q)
def rain(im,t,n=240,seed=2,a=.10,ang=.12,speed=2600,ln=70,col=(1.1,1.,.92)):
    r=np.random.default_rng(seed); x0=r.random(n); y0=r.random(n); d=.5+r.random(n); q=[]
    for i in range(n):
        y=((y0[i]*(H+300)+t*speed*d[i])%(H+300))-150; k=int((y0[i]*(H+300)+t*speed*d[i])//(H+300)); x=((x0[i]+k*.618)%1.)*(W+300)-150+ang*(y-H/2); L=ln*d[i]; q.append((x,y,ang*L,L,.55+.5*d[i],a*d[i]*col[0]*3,a*d[i]*col[1]*3,a*d[i]*col[2]*3))
    streaks(im,q)
# ---------- yazi
FN={'sub':'fonts/gf/ofl/barlowcondensed/BarlowCondensed-SemiBold.ttf','subb':'fonts/gf/ofl/barlowcondensed/BarlowCondensed-Bold.ttf','lab':'fonts/gf/ofl/barlowcondensed/BarlowCondensed-Medium.ttf','mono':'fonts/gf/ofl/ibmplexmono/IBMPlexMono-Medium.ttf','big':'fonts/gf/ofl/bigshouldersdisplay/BigShouldersDisplay[wght].ttf','bebas':'fonts/gf/ofl/bebasneue/BebasNeue-Regular.ttf','it':'fonts/gf/ofl/barlowcondensed/BarlowCondensed-MediumItalic.ttf'}
@functools.lru_cache(None)
def font(k,s):
    f=ImageFont.truetype(R+FN[k],s)
    if k=='big': f.set_variation_by_axes([900])
    return f
@functools.lru_cache(4096)
def text(s,k='sub',size=60,col=(255,255,255),tr=0.,sh=0.,sha=.0):
    """premultiplied BGRA float; sh: golge yaricapi"""
    f=font(k,size); a,d=f.getmetrics(); xs=[]; x=0
    for i,ch in enumerate(s): xs.append(x); x+=f.getlength(ch)+tr if tr else f.getlength(s[:i+1])-f.getlength(s[:i])
    w=int(x-tr if tr else f.getlength(s))+1; p=int(sh*3)+6; im=Image.new('L',(w+2*p,a+d+2*p),0); dr=ImageDraw.Draw(im)
    if tr:
        for ch,xx in zip(s,xs): dr.text((p+xx,p),ch,fill=255,font=f)
    else: dr.text((p,p),s,fill=255,font=f)
    m=np.asarray(im,np.float32)/255; o=np.zeros(m.shape+(4,),np.float32); al=m
    if sh: g=np.clip(cv2.GaussianBlur(m,(0,0),sh)*1.8,0,1)*sha; al=m+g*(1-m)
    for c in range(3): o[:,:,c]=m*col[2-c]
    o[:,:,3]=al; o.flags.writeable=False; return o,p
def blit(fr,o,x,y,a=1.):
    h,w=o.shape[:2]; x=int(round(x)); y=int(round(y)); x0,y0=max(0,x),max(0,y); x1,y1=min(fr.shape[1],x+w),min(fr.shape[0],y+h)
    if x1<=x0 or y1<=y0 or a<=0: return
    s=o[y0-y:y1-y,x0-x:x1-x]; d=fr[y0:y1,x0:x1].astype(np.float32); fr[y0:y1,x0:x1]=np.clip(d*(1-s[:,:,3:]*a)+s[:,:,:3]*a,0,255).astype(np.uint8)
def put(fr,s,x,y,k='sub',size=60,col=(255,255,255),a=1.,anc='l',tr=0.,sh=0.,sha=0.):
    if a<=0 or not s: return 0
    o,p=text(s,k,size,tuple(col),tr,sh,sha); w=o.shape[1]-2*p; x=x-(w/2 if anc=='c' else w if anc=='r' else 0); blit(fr,o,x-p,y-p,a); return w
def rect(fr,x,y,w,h,col,a=1.):
    x0,y0,x1,y1=[int(round(v)) for v in (x,y,x+w,y+h)]; x0=max(0,x0);y0=max(0,y0);x1=min(fr.shape[1],x1);y1=min(fr.shape[0],y1)
    if x1>x0 and y1>y0: s=fr[y0:y1,x0:x1]; fr[y0:y1,x0:x1]=(s*(1-a)+np.float32(col[::-1])*a).astype(np.uint8)
def dark(fr,y0,y1,a=.6): # yumusak yatay karartma (yazi alti)
    h=y1-y0; g=(np.sin(np.linspace(0,np.pi,h))**1.2*a).astype(np.float32)[:,None,None]; fr[y0:y1]=(fr[y0:y1]*(1-g)).astype(np.uint8)
