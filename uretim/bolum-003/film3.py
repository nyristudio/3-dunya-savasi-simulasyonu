import sys,ast; sys.path[:0]=['/home/claude/ww3/engine','/home/claude/ww3/b3']
from fx import *
from fx import _grid
import shots1 as s1, shots4 as s4, shots5 as s5
from shots4 import A
from shots5 import rrect
from tl3 import CUT,END,SIYAH,KARAR,BITIS,VO,KES,at
T0=dict(CUT); ORD=[k for k,_ in CUT]; NXT={k:(CUT[i+1][1] if i+1<len(CUT) else END) for i,(k,_) in enumerate(CUT)}
W_=(255,255,255); AC=(255,206,120); RD=(255,84,70); KR=(226,48,42); MV=(36,104,196); BL=(120,186,255)
_t=ast.parse(open('/home/claude/ww3/b2/film2.py').read()); _al={'fit','satir','flash','secenek','ekran','yirt','L'}
exec(compile(ast.Module(body=[x for x in _t.body if isinstance(x,ast.FunctionDef) and x.name in _al],type_ignores=[]),'film2','exec'))
def pl(n): return A(n,lambda:Plate(n))
def ga(x,m,s): return np.exp(-((x-m)/s)**2)
# ------------------------------------------------------------------ yuzlere hayat: goz kirpma, bakis, cene
def _interp(p,x): p=np.float32(p); return np.interp(x,p[:,0],p[:,1]).astype(np.float32)
SOL=dict(x=(372,672),ye=[(372,1284),(410,1258),(455,1234),(500,1222),(550,1224),(600,1240),(640,1272),(672,1306)],yl=[(372,1286),(410,1306),(455,1320),(500,1327),(550,1326),(600,1318),(640,1312),(672,1308)],yc=1192,ir=(505,1270))
SAG=dict(x=(972,1252),ye=[(972,1300),(1010,1268),(1050,1236),(1090,1214),(1130,1211),(1170,1222),(1210,1246),(1252,1282)],yl=[(972,1302),(1010,1306),(1050,1318),(1090,1322),(1130,1322),(1170,1314),(1210,1300),(1252,1284)],yc=1172,ir=(1096,1262))
def goz(c,bak=(0.,0.)):   # c: kapanma 0-1, bak: gozbebegi kaymasi (kaynak px)
    def f(mx,my,dp):
        dx=np.zeros_like(mx); dy=np.zeros_like(my)
        for e in (SOL,SAG):
            x0,x1=e['x']; m=(mx>x0)&(mx<x1)&(my>e['yc'])&(my<1345)
            if not m.any(): continue
            x,y=mx[m],my[m]; ye,yl=_interp(e['ye'],x),_interp(e['yl'],x)
            if bak[0] or bak[1]:
                r=np.hypot((x-e['ir'][0])/118,(y-e['ir'][1])/74); w=np.clip(1-r,0,1); w=w*w*(3-2*w); w=np.minimum(1,w*1.6)*np.clip((y-ye)/9,0,1)*np.clip((yl-y)/9,0,1); dx[m]=-bak[0]*w; dy[m]=-bak[1]*w
            if c>0:
                yk=ye+(yl-ye+3)*c; b=y<yk; K_=13.; kr=y>yk-K_; sy=np.where(kr,ye-(yk-y),e['yc']+(y-e['yc'])*np.maximum(ye-K_-e['yc'],2)/np.maximum(yk-K_-e['yc'],2)); v=dy[m]; h=dx[m]; v[b]=(sy-y)[b]; h[b]=0; dy[m]=v; dx[m]=h
        return dx,dy,dx,dy,0.
    return f
def kirp(t,*an):   # goz kirpma egrisi
    c=0.
    for a in an:
        v=t-a
        if 0<=v<.26: c=max(c,eio(v/.085) if v<.085 else 1. if v<.125 else 1-eio((v-.125)/.135))
    return c
def cene(j):  # anne: alt cene j kaynak px iner
    if j<=.05: return None
    def f(mx,my,dp):
        wx=np.clip((mx-676)/60,0,1)*np.clip((968-mx)/60,0,1); wx=wx*wx*(3-2*wx); y0=792+4*np.clip(np.abs(mx-832)/80,0,1.2); J=j*wx*np.clip((925-my)/95,0,1); q=np.where(my>y0+J,J,np.where(my>y0,my-y0,0)); z=np.zeros_like(mx); return z,-q.astype(np.float32),z,-q.astype(np.float32),0.
    return f
_zarf={}
def zarf(i,t):   # i. replikte ses siddeti (0-1): agiz icin
    if i not in _zarf:
        import subprocess; from tl3 import KAY; k,a,b,_=VO[i]; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',KAY[k],'-f','f32le','-ac','1','-ar','8000','-'],capture_output=True).stdout,np.float32); e=np.array([np.sqrt((x[j:j+240]**2).mean()) for j in range(0,max(1,len(x)-240),80)]); e=np.convolve(e,np.hanning(9)/np.hanning(9).sum(),'same'); _zarf[i]=e/e.max()
    v=int((t-VO[i][3])*100); return float(_zarf[i][v]) if 0<=v<len(_zarf[i]) else 0.
def damla(im,t,x0,x1,y0,y1,n=22,sd=4,g=1.):   # yuzden suzulen su
    r=np.random.default_rng(sd); q=[]
    for i in range(n):
        ph,sp,xx=r.random(),.45+.5*r.random(),r.random(); a=(ph+t*sp)%1; x=x0+(x1-x0)*xx; y=y0+a*a*(y1-y0); e=.30*g*math.sin(math.pi*a); q.append((x,y,0,12+30*a,1.4,e*1.05,e,e*.92))
    im=np.ascontiguousarray(im.astype(np.float32)); streaks(im,q); return im
def isik(im,P_,ma,kr,g=1.,taban=.20):   # yuze iki yandan isik: solda mavi (Amerika), sagda kirmizi (Rusya)
    x=P_.mx/P_.w; y=P_.my/P_.h; n=A('yuznx',lambda:_nx(P_)); nx=cv2.remap(n,P_.mx/4,P_.my/4,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); s=(x-.497)*2.6+nx*1.15
    wl=1/(1+np.exp(np.clip((s+.10)*7,-30,30))); wr=1/(1+np.exp(np.clip(-(s-.10)*7,-30,30))); L_=np.maximum(im@np.float32([.15,.55,.30]),0); L_=L_**1.06*1.25
    o=(L_*wl*ma*g)[:,:,None]*np.float32([1.60,.86,.28])+(L_*wr*kr*g)[:,:,None]*np.float32([.26,.30,1.62])+im*taban; return o
def _nx(P_):
    d=cv2.resize(P_.d,(P_.w//4,P_.h//4),interpolation=cv2.INTER_AREA); d=cv2.GaussianBlur(d,(0,0),7); g=cv2.Sobel(d,cv2.CV_32F,1,0,ksize=5)/128*P_.w/4; g=-g; g=np.clip(g/ (np.percentile(np.abs(g),96)+1e-6),-1.3,1.3); return cv2.GaussianBlur(g,(0,0),4)
def pano(name,h,t,sd,z=1.,cx=.5,cy=.5,k=0.,warp=None,ox=14,sh=3.5):
    P_=pl(name); sx,sy,r=shake(t,sh,.5,sd); zb=max(1.,1.5*h/P_.h)*1.035; im,d=P_.render(zoom=zb*z*(1+.055*k),cx=cx,cy=cy,rot=r,sx=sx,sy=sy,ox=lerp(-ox,ox,k)*(1 if sd%2 else -1),z=.05*k,f=.45,w=W,h=h,warp=warp)
    if name in ('b2_abd','b2_rus'): f=cv2.resize(fog(t,W//4,max(8,h//4),1.4,12,-3,40+sd),(W,h)); im=im*(1-.10*f[:,:,None])+.05*f[:,:,None]
    return im
# ------------------------------------------------------------------ 1) uc serit: Amerika / adam / Rusya
CIZ=8
def serit(t,u,n,hA=640,hB=636):
    hM=H-hA-hB-2*CIZ; k=t/2.75; on=lambda a,b: ss(a-.05,a+.07,t)*(1-ss(b,b+.22,t)); ka,kb,km=on(at(0,.76),1.98),on(at(0,2.03),9.),max(1-ss(.62,.84,t),0)
    gz=.13*math.exp(-t*7.5); pn=lambda a: gz+.04*t/2.75+.065*math.exp(-max(0,t-a)*9)*(t>=a); la=.74+.62*ka; lb=.62+.60*kb; lm=.80+.45*km+.12*(ka+kb)
    im=np.zeros((H,W,3),np.float32); im[:hA]=pano('b2_abd',hA,t,1,1+pn(at(0,.76)),.47,.372,k)*la; im[H-hB:]=pano('b2_rus',hB,t,2,1+pn(at(0,2.03)),.50,.395,k)*lb
    if hM>12:
        m=pano('b3_yuz',hM,t,3,1.02+.09*k+1.25*gz,.497,.513-.012*k,k,goz(kirp(t,1.62)),ox=9); m=isik(m,pl('b3_yuz'),.95+.55*ka,.95+.55*kb,1.12,.34)*lm; im[hA+CIZ:hA+CIZ+hM]=m
    fr=finish(im,n,'neutral',sat=1.06,con=.26,bloom=.40,thr=.55,vig=.40); rect(fr,0,hA,W,CIZ,(0,0,0),1.); rect(fr,0,H-hB-CIZ,W,CIZ,(0,0,0),1.)
    return fr,ka,kb
def etiket(fr,s,x,y,col,a,z,p=0.):   # ulke adi: vurgulu kelime
    f=int(z*(1+.10*p)); w=font('big',f).getlength(s); rect(fr,x-22,y+int(f*.13),w+44,int(f*.92),col,.92*a); put(fr,s,x,y,'big',f,W_,a,'l',0,5,.4)
def serit_y(fr,t,o=1.):
    pa=math.exp(-max(0,t-at(0,.76))*8)*(t>=at(0,.76)); pb=math.exp(-max(0,t-at(0,2.03))*8)*(t>=at(0,2.03)); etiket(fr,'AMERİKA',64,508,MV,o,100,pa); etiket(fr,'RUSYA',64,1312,KR,o,100,pb)
    dark(fr,900,1276,.62); put(fr,"TÜRKİYE'Yİ SEN YÖNETİYORSUN",540,908,'subb',54,AC,o,'c',2,9,.95); z=1+.10*math.exp(-t*8); satir(fr,'BU ADAMI',987,500,W_,o,z); satir(fr,'KİME VERİRSİN?',1140,880,W_,o,z)
# ------------------------------------------------------------------ 2) iki lider (kurgu)
def lider(t,u,n):
    q=eio(u/.32); hA=int(round(lerp(640,956,q)/4)*4); hB=int(round(lerp(636,956,q)/4)*4); kon=lambda a,b: ss(a-.06,a+.06,t)*(1-ss(b,b+.16,t)); ka,kb=kon(2.94,3.96),kon(3.94,5.4)
    if H-hA-hB-2*CIZ>12: fr,_,_=serit(2.74,2.74,n,hA,hB); serit_y(fr,2.74,1-ss(0,.10,u)); return fr
    k=u/2.5; la=1.30*(1-.40*(1-ka)*ss(0,.3,u)); lb=1.08*(1-.42*(1-kb)*ss(0,.3,u)); im=np.zeros((H,W,3),np.float32); im[:956]=pano('b2_abd',956,t,1,1.02,.5,.485,k)*la; im[964:]=pano('b2_rus',956,t,2,1.02,.5,.485,k)*lb; Y=_grid(W,H)[1]; im+=np.exp(-np.abs(Y-960)/20)[:,:,None]*np.float32([1.1,.9,.7])*.14
    fr=finish(im,n,'neutral',sat=1.02,con=.26,bloom=.42,thr=.55,vig=.55); dark(fr,150,420,.35); rect(fr,0,957,W,6,(0,0,0),1.); xs=np.arange(0,W,6); r=np.random.default_rng(int(t*24)); amp=(26*np.exp(-((xs-540)/300)**2)*max(ka,kb)*(.35+.65*r.random(len(xs)))).astype(int); col=(150,196,255) if ka>kb else (255,150,120)
    for x_,a_ in zip(xs,amp): rect(fr,int(x_),960-a_,3,2*a_+2,col,.95)
    dark(fr,560,957,.55); dark(fr,1180,1600,.5); s4.cap(fr,64,792,'AMERİKA','BEYAZ SARAY',ss(.30,.42,u),bs=86); s4.cap(fr,64,1000,'RUSYA','KREMLİN',ss(.30,.42,u),bs=86)
    a=ss(2.96,3.08,t); put(fr,'“Onu bize verin.”',540,630,'it',108,W_,a*(.35+.65*ka),'c',0,12,.95); a=ss(3.98,4.10,t); put(fr,'“Onu bize verin.”',540,1330,'it',108,W_,a,'c',0,12,.95); return fr
# ------------------------------------------------------------------ 3) kapi: anne ve ayni yuz
def anne(t,u,n,z=1.,cx=.497,cy=.5,k=0.,j=0.,par=1.):
    im=pano('b3_ev',H,t,5,z,cx,cy,k,cene(j),ox=20,sh=5); P_=pl('b3_ev'); x,y=P_.mx/P_.w,P_.my/P_.h; lmb=ga(x,.588,.05)*ga(y,.185,.07); im=im*(1+lmb*.35*(.6+.4*math.sin(t*9)))[:,:,None]*np.float32([1.04,1.0,1.02])*1.22*par
    g=np.random.default_rng(int(t*11)); sl=.72+.28*math.sin(t*23+1)*g.random(); kz=(ga(P_.mx,778,46)*ga(P_.my,648,26)+ga(P_.mx,905,40)*ga(P_.my,640,24)); L_=im.max(2); im+=(kz*np.clip(L_-.30,0,1)*1.1*sl)[:,:,None]; return im   # gozyasi parlamasi
def yuz(t,u,n,z,cx,cy,k,c=0.,bak=(0.,0.),ma=.55,kr=0.,taban=.72,g=1.,dam=1.):
    im=pano('b3_yuz',H,t,3,z,cx,cy,k,goz(c,bak),ox=10,sh=5); im=isik(im,pl('b3_yuz'),ma,kr,g,taban); return damla(im,t,300,790,520,1500,22,4,dam)
GZ=(.497,.452)   # iki gozun ortasi
def kapi(t,u,n):
    if u<1.15:
        k=u/1.15; im=anne(t,u,n,1.02+.05*math.exp(-u*9),.485,.5,k,15*zarf(3,t)); fr=finish(im,n,'cold',sat=1.02,con=.24,bloom=.40,thr=.55,vig=.62,grain=.06); s4.cap(fr,64,360,'İSTANBUL','BİR ANNENİN EVİ',ss(.06,.20,u)); return fr
    if u<2.60:
        v=u-1.15; im=yuz(t,u,n,1.78+.06*math.exp(-v*10),GZ[0],GZ[1]+.004,v/1.45,kirp(t,7.18),(0,0),.75,0.,.62,1.05); im=flash(im,v,17,.20); return finish(im,n,'cold',sat=.94,con=.26,bloom=.30,thr=.6,vig=.72,grain=.07)
    v=u-2.60; im=anne(t,u,n,1.52+.05*math.exp(-v*10),.505,.455,v/.9,0,1.0); im=flash(im,v,17,.18); return finish(im,n,'cold',sat=.98,con=.28,bloom=.36,thr=.55,vig=.72,grain=.065)
# ------------------------------------------------------------------ 4) iki yarim fotograf
KY=[(299,310),(332,287),(680,287),(980,283),(1180,278),(1355,275),(1385,283),(1381,450),(1380,520),(1399,850),(1417,995),(1410,1026),(1300,1037),(1180,1044),(980,1049),(700,1049),(540,1047),(340,1041),(317,1036),(284,1017),(283,990),(289,850),(298,520)]
def _foto():
    import os
    u=cv2.imread(R+'assets/b3_resim_u.png'); h,w=u.shape[:2]; m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(KY)*8],255,cv2.LINE_AA,3); p=R+'assets/b3_masa_u.png'
    if not os.path.exists(p):
        import torch; from torch.jit._serialization import load as _y; torch.jit.load=_y; import prep
        q=cv2.dilate(m,np.ones((41,41),np.uint8)); q[1040:1110,280:760]=255; z=prep.lama(cv2.resize(u,(w//2,h//2),interpolation=cv2.INTER_AREA),cv2.resize(q,(w//2,h//2),interpolation=cv2.INTER_NEAREST)); z=cv2.resize(z,(w,h),interpolation=cv2.INTER_CUBIC); s=cv2.GaussianBlur(q,(0,0),6).astype(np.float32)[:,:,None]/255; cv2.imwrite(p,(u*(1-s)+z*s).astype(np.uint8))
    b=cv2.imread(p); r=np.random.default_rng(12); ys=np.arange(h); g=np.cumsum(r.normal(0,1.5,h)); g=g-np.linspace(g[0],g[-1],h); g=cv2.GaussianBlur(g.astype(np.float32)[:,None],(0,0),2.)[:,0]; X=np.arange(w)[None,:]; cx=833+g+10*np.sin(ys/67.)
    e1=(r.normal(0,1,h).cumsum()); e1=np.abs(cv2.GaussianBlur((e1-e1.mean()).astype(np.float32)[:,None],(0,0),3)[:,0]); e1=3+7*e1/e1.max()
    f=np.clip(u.astype(np.float32)*1.0,0,255); o={}
    for k,sg in (('L',-1),('R',1)):
        d=(X-cx[:,None])*sg; a=np.clip(d+.5+(e1[:,None] if k=='R' else 0),0,1)*(m/255.); kg=np.clip(1-(d-(2 if k=='L' else -e1[:,None]))/ (e1[:,None]+1.5),0,1)*(d<e1[:,None]+2); px=f*(1-kg[:,:,None]*.88)+np.float32([196,206,208])*(kg*.88)[:,:,None]*(.86+.14*r.random((h,w,1))); o[k]=np.dstack([px*a[:,:,None],a*255]).astype(np.uint8)
    return dict(bg=b,**o,w=w,h=h)
def kat(im,o,M,sh=0.,sd=(10,16),gol=.75):
    y=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_AREA if abs(M[0,0])<.95 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); a=y[:,:,3].astype(np.float32)/255; s=cv2.GaussianBlur(np.roll(np.roll(a,sd[1],0),sd[0],1),(0,0),9+sh)*gol; im=im*(1-s*(1-a))[:,:,None]; return im*(1-a[:,:,None])+y[:,:,:3].astype(np.float32)
def don(ang,s,px,py,tx,ty): c,q=math.cos(ang)*s,math.sin(ang)*s; return np.float32([[c,-q,tx-c*px+q*py],[q,c,ty-q*px-c*py]])
def resim(t,u,n):
    f=A('foto3',_foto); v=t-KES; z=(.865+.055*eio(u/2.5))*(1+.035*math.exp(-max(0,v)*8)*(v>=0)); sx,sy,r=shake(t,5,.6,31); hh=hit(t,KES,20,8,11); cx,cy=540+sx+hh[0],912+sy+hh[1]; B=lambda a,ox,oy: don(a+r,z,843+ox,664+oy,cx,cy)
    im=cv2.warpAffine(f['bg'],B(0,0,0),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT,borderValue=(14,13,13)).astype(np.float32)
    ac=ss(8.72,8.95,t); jl=5*math.exp(-max(0,v)*9)*math.sin(max(0,v)*60)*(v>=0); im=kat(im,f['L'],don(-.022*(1-eo(max(0,v+.05)/.12))+r,z,843+26*(1-eo(max(0,v+.05)/.12))+jl,664,cx,cy))
    p=clamp((t-(KES-.62))/.62); q=p*p*(3-2*p); q=q*.35+.65*p**3   # sag yarim hizlanarak gelir
    if t>=KES-.62: im=kat(im,f['R'],don(lerp(.34,0,q)+r,z*lerp(1.12,1,q),843-lerp(900,0,q),664-lerp(230,0,q),cx,cy),(1-q)*22,(10+int(40*(1-q)),16+int(60*(1-q))))
    im=im/255; X,Y=_grid(W,H); sp=.40+.80*np.exp(-(((X-540)/580)**2+((Y-862)/560)**2)); im=im*sp[:,:,None]*np.float32([.94,1.,1.07])*(.25+.75*ac)
    if v>=0: im+=np.exp(-((X-cx+8)/ (10+260*v))**2)[:,:,None]*np.float32([.85,.95,1.05])*.55*math.exp(-v*9)*(np.abs(Y-912)<360)[:,:,None]
    toz=np.zeros((1,8)); e=[]; rg=np.random.default_rng(3)
    for i in range(34): a,b,c_=rg.random(3); y=(b*H-t*18*(.5+c_))%H; e.append((a*W+20*math.sin(t*.6+i),y,.6,-.8,1.2+c_,.10*c_,.10*c_,.12*c_))
    im=np.ascontiguousarray(im.astype(np.float32)); streaks(im,e); fr=finish(im,n,'neutral',sat=.94,con=.20,bloom=.34,thr=.62,vig=.55,grain=.055); a=ss(KES+.02,KES+.12,t); dark(fr,350,560,.25)
    if a>0: satir(fr,'İKİ BEBEK',372,660,W_,a,1+.20*math.exp(-max(0,v)*12))
    return fr
# ------------------------------------------------------------------ 5) yarim yarim: ogul / kapidaki
def _yy():
    f=cv2.imread(R+'assets/b2_foto_u.png'); y=cv2.imread(R+'assets/b3_yuz_u.png'); a=cv2.warpAffine(f,don(0,1.149,806,638,540,800),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255; b=cv2.warpAffine(y,don(0,.668,806,1272,540,800),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255; return a,b
def yariyuz(k=0.,sep=0.,par=(1.,1.),z0=1.02,dy=0.):   # sol: ogul (izli, gunesli), sag: kapidaki (izsiz, islak)
    a,b=A('yy',_yy); X,Y=_grid(W,H); z=z0+.05*k; M=lambda dx: np.float32([[z,0,540-540*z+dx],[0,z,800-800*z+dy]]); a=cv2.warpAffine(a,M(-sep),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*np.float32([.70,.76,.86])*par[0]; b=cv2.warpAffine(b,M(sep),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*np.float32([1.22,1.04,.86])*par[1]; m=np.clip((X-540)/2.+.5,0,1)[:,:,None]; im=a*(1-m)+b*m; dk=np.clip((Y-1240)/420,0,1)[:,:,None]; return im*(1-.88*dk)+np.exp(-((X-540)/(3+sep))**2)[:,:,None]*np.float32([1.,.95,.9])*.5*(1-dk)
def yarim(t,u,n):
    im=yariyuz(u/.75,3*math.exp(-u*9)); im=flash(im,u,15,.6); hh=hit(t,T0['yarim'],16,8,12); im=cv2.warpAffine(im.astype(np.float32),np.float32([[1,0,hh[0]],[0,1,hh[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE); fr=finish(im,n,'neutral',sat=1.02,con=.20,bloom=.26,thr=.7,vig=.5,grain=.05); dark(fr,150,420,.35); satir(fr,'AYNI YÜZ',1290,860,W_,1.,1+.14*math.exp(-u*12)); return fr
# ------------------------------------------------------------------ 6) telefon
def tel(t,u,n,scr=None):
    eski=s5.phone_ui; s5.phone_ui=scr or ekran
    try: return s5.s_telefon(60.55+u+.05,u+.05,n)
    finally: s5.phone_ui=eski
def ekran2(sn,am):   # hat acik: konusma ekrani
    def f(q):
        s=A('ek0',lambda:ekran(0.)).copy(); yy=slice(1400,1760); g=cv2.GaussianBlur(cv2.resize(s[1250:1400],(90,36)),(0,0),6); s[1400:1760]=cv2.resize(g,(900,360),interpolation=cv2.INTER_CUBIC); s[170:262]=cv2.GaussianBlur(cv2.resize(s[100:170],(900,92)),(0,0),20); put(s,'hat açık',450,190,'lab',58,(140,232,170),1.,'c',1); s[1230:1400]=cv2.GaussianBlur(cv2.resize(s[1230:1400],(90,17)),(0,0),4).repeat(10,0).repeat(10,1)[:170,:900]
        put(s,'00:%02d'%sn,450,1236,'mono',84,W_,1.,'c',0); r=np.random.default_rng(int(q*1000)+3)
        for i in range(27): h=int(10+150*am*math.exp(-((i-13)/8.)**2)*(.35+.65*r.random())); rect(s,450+(i-13)*24-6,1450-h//2,12,h,(140,232,170),.95)
        cv2.circle(s,(450,1640),104,(58,58,232),-1,cv2.LINE_AA); B=np.array([(-50,16),(-50,-6),(-30,-24),(30,-24),(50,-6),(50,16),(26,16),(22,0),(-22,0),(-26,16)],float)*1.05; cv2.fillPoly(s,[np.round((B+[450,1640])*8).astype(np.int32)],W_,cv2.LINE_AA,3); return s
    return f
# ------------------------------------------------------------------ 7) uyari
def uyari(t,u,n):
    if u<1.0:
        im=yuz(t,u,n,2.12+.08*math.exp(-u*10),GZ[0],GZ[1]+.002,u,0.,(7*ss(.62,.72,u),0),.80,0.,.55,1.05); im=flash(im,u,17,.18); return finish(im,n,'cold',sat=.90,con=.30,bloom=.30,thr=.6,vig=.80,grain=.075)
    v=u-1.0; im=anne(t,u,n,2.02+.07*math.exp(-v*10),.507,.428,v/1.25,0,.96); im=flash(im,v,17,.18); return finish(im,n,'cold',sat=.95,con=.30,bloom=.34,thr=.55,vig=.80,grain=.07)
# ------------------------------------------------------------------ 8) vermezsen
def savas(t,u,n):
    if u<1.5: fr=s5.s_kapat(38.4+u*1.15,u*2.2,n); ad,yon,col=('RUSYA','KUZEYDEN',KR); v=u
    else: v=u-1.5; fr=s5.s_ac(42.6+v*1.15,v*2.4,n); ad,yon,col=('AMERİKA','GÜNEYDEN',MV)
    dark(fr,340,660,.45); dark(fr,1040,1330,.35); satir(fr,'VERMEZSEN',392,860,W_,1.,1+.14*math.exp(-u*11)); q=ss(.05,.17,v); f=104; w=font('big',f).getlength(ad); rect(fr,64-22,1120+14,w+44,96,col,.92*q); put(fr,ad,64,1120,'big',f,W_,q,'l',0,5,.4); put(fr,yon,64+w+44,1154,'subb',54,W_,q,'l',2,9,.95); return fr
# ------------------------------------------------------------------ 9) karar
def karar(t,u,n):
    k=u/4.5; nb=.88+.12*math.exp(-(t%1)*5); im=yuz(t,u,n,1.02,.497,.497,k,kirp(t,19.9,21.62),(0,0),1.30*nb,1.30*nb,.14,1.05,1.2); im=flash(im,u,18,.12); fr=finish(im,n,'neutral',sat=1.10,con=.30,bloom=.40,thr=.55,vig=.62,grain=.06); dark(fr,330,640,.55); dark(fr,1010,1600,.62); q=ss(.06,.18,u); satir(fr,'ONU KİME VERİRSİN?',446,920,W_,q,1+.10*math.exp(-u*10))
    secenek(fr,108,1130,'A','AMERİKA','Rusya düşman olur',MV,(u-.55)/.25); secenek(fr,108,1282,'B','RUSYA','Amerika düşman olur',KR,(u-.80)/.25); return fr
# ------------------------------------------------------------------ 10) telefonu kimse acmadi
def son(t,u,n):
    if t>=SIYAH: return np.zeros((H,W,3),np.uint8)
    am=zarf(12,t); fr=tel(t,.9+u*.25,n,ekran2(1+int(u),am)); return fr
# ------------------------------------------------------------------ ust serit, geri sayim, alt yazi
def ust(fr,t):
    if t>=SIYAH: return
    b=.45+.55*((t%1)<.55); o=np.zeros((20,20,4),np.float32); yy,xx=np.mgrid[0:20,0:20]; m=np.clip(8.5-np.hypot(xx-9.5,yy-9.5),0,1).astype(np.float32); o[:,:,2]=m*236; o[:,:,1]=m*54; o[:,:,0]=m*48; o[:,:,3]=m; blit(fr,o,62,261,.92*b); put(fr,'SİMÜLASYON · 3. BÖLÜM',92,250,'subb',33,W_,.94,'l',2.5,5,.8)
    if t<KARAR: s='KARARA %02d SN'%max(1,math.ceil(KARAR-t-1e-6)); put(fr,s,1018,250,'subb',33,AC,.95,'r',2,5,.8); return
    put(fr,'KOMUTA SENDE',1018,250,'lab',33,(235,240,244),.88,'r',2,5,.75)
    if t>=BITIS: return
    left=max(0,math.ceil(BITIS-t-1e-6)); s='00:%02d'%left; z=int(104*(1+.16*math.exp(-((t-BITIS)%1)*10))); f=font('big',z); cw=max(f.getlength(c) for c in '0123456789')+3; co=f.getlength(':')+8; x=540-(4*cw+co)/2; y=366-z*.60
    for c in s: w=co if c==':' else cw; put(fr,c,x+w/2,y-(z*.05 if c==':' else 0),'big',z,RD,1.,'c',0,10,.85); x+=w
SUB=[L(5.40,6.38,[('“Sen…',5.42,W_)],y=1400,it=True,sz=100),
 L(6.40,7.82,[('benim',at(4,.98),W_),('oğlum',at(4,1.32),AC)],[('değilsin.”',at(4,1.58),RD)],y=1340,it=True,sz=100),
 L(7.96,8.72,[('“Değilim.”',8.00,W_)],y=1400,it=True,sz=104),
 L(8.80,10.02,[('“Aynı',at(6,1.08),W_),('gün',at(6,1.34),W_),('doğduk.”',at(6,1.48),AC)],y=1420,it=True,sz=100),
 L(13.02,13.98,[('“Telefonu',at(7,2.37),W_),('açma.',at(7,2.76),RD)],y=1400,it=True,sz=100),
 L(14.06,15.22,[('Arayan',at(8,3.43),W_),('oğlun',at(8,3.74),AC)],[('değil.”',at(8,4.02),RD)],y=1340,it=True,sz=100),
 L(15.40,16.72,[('İki',at(9,1.10),W_),('süper',at(9,1.40),AC),('güce',at(9,1.80),AC),('karşı',at(9,2.16),W_)],y=1370,sz=86),
 L(16.76,18.22,[('tek',at(9,2.50),W_),('başınasın.',at(9,2.76),RD)],y=1370,sz=100),
 L(23.00,24.94,[('“Anne…',at(12,.06),W_)],[('yanındaki',at(12,.98),W_),('kim?”',at(12,1.44),RD)],y=1440,it=True,sz=104)]
def subs(fr,t):
    for s in SUB:
        if not s['a']<=t<s['b']: continue
        k='it' if s['it'] else 'subb'; f=font(k,s['sz']); sp=f.getlength(' ')*1.1; o=1-ss(s['b']-.08,s['b'],t); y=s['y']
        for r in s['rows']:
            ws=[f.getlength(w) for w,_,_ in r]; x=540-(sum(ws)+sp*(len(r)-1))/2
            for (w,a,c),wd in zip(r,ws): q=ss(a-.05,a+.07,t); put(fr,w,x,y+8*(1-q),k,s['sz'],c,q*o,'l',0,11,.95); x+=wd+sp
            y+=int(s['sz']*1.10)
def frame(n):
    t=n/FPS; k=[q for q in ORD if T0[q]<=t+1e-6][-1]; u=t-T0[k]
    if k=='serit': fr,_,_=serit(t,u,n); serit_y(fr,t)
    else: fr=globals()[k](t,u,n)
    if k in ('kapi','uyari','tel') : dark(fr,1270,1640,.24)
    if k=='savas': dark(fr,1330,1540,.35)
    if k=='son' and t<SIYAH: dark(fr,1330,1720,.70); a=ss(.05,.16,u)*(1-ss(1.9,2.0,u)); dark(fr,340,520,.4); satir(fr,'TELEFONU KİMSE AÇMADI',382,900,W_,a) if a>0 else None
    subs(fr,t); ust(fr,t); return fr
if __name__=='__main__':
    import time
    for a in sys.argv[1:]: s=time.time(); f=frame(int(round(float(a)*FPS))); cv2.imwrite(f'/home/claude/ww3/b3/bak/{float(a):05.2f}.png',f); print(a,round(time.time()-s,1),flush=True)
