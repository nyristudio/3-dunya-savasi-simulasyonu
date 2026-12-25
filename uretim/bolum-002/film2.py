import sys; sys.path[:0]=['/home/claude/ww3/engine','/home/claude/ww3/b2']
from fx import *
from fx import _grid
import shots1 as s1, shots4 as s4, shots5 as s5
from shots4 import A
from shots5 import water,glint,rrect,heart
from tl2 import CUT,END,SIYAH,VO,VUR,at
T0=dict(CUT); ORD=[k for k,_ in CUT]; NXT={k:(CUT[i+1][1] if i+1<len(CUT) else END) for i,(k,_) in enumerate(CUT)}
W_=(255,255,255); AC=(255,206,120); RD=(255,84,70); KR=(226,48,42); MV=(36,104,196)
K768=1620/756; SX=lambda x:(x-6)*K768; SY=lambda y:y*K768   # 768'lik cizimden kaynak pikseline
def fit(s,w,k='big'):
    z=300
    for _ in range(12):
        q=font(k,int(z)).getlength(s); z*=w/q
        if abs(w/q-1)<.004: break
    return int(z)
def satir(fr,s,y,w,col,a,zoom=1.,sha=.92,cx=540):   # tek satir afis yazisi; y: buyuk harfin ustu; alt kenari doner
    z=int(fit(s,w)*zoom); f=font('big',z); b=f.getbbox('H'); put(fr,s,cx,y-b[1],'big',z,col,a,'c',0,14,sha); return y+b[3]-b[1]
def flash(im,u,d=16,g=.35): im+=np.float32([.7,.8,1.])*math.exp(-u*d)*g; return im
# ------------------------------------------------------------------ 1) hayalet gemi, koprunun altinda
def _hw():
    m=np.zeros((720,405),np.uint8); q=np.float32([(0,.708),(.215,.708),(.30,.716),(.42,.728),(.507,.739),(.60,.727),(.72,.712),(.83,.704),(1,.704),(1,1),(0,1)])*[405,720]; cv2.fillPoly(m,[np.round(q).astype(np.int32)],255); return cv2.GaussianBlur(m,(0,0),2.).astype(np.float32)/255
s4._a['b2_hayaletwm']=_hw()
def _hp():
    P_=Plate('b2_hayalet'); h,w=P_.h,P_.w; y0=int(.735*h); u=P_.u[y0:]; g=u.max(2).astype(np.float32); o=cv2.GaussianBlur(cv2.morphologyEx(u.max(2),cv2.MORPH_OPEN,np.ones((9,31),np.uint8)),(0,0),6).astype(np.float32); X=np.arange(w,dtype=np.float32)[None,:]/w; yan=np.clip((.17-X)/.03,0,1)+np.clip((X-.84)/.03,0,1); m=np.clip((g-o-16)/14,0,1)*yan; m=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)),(0,0),2.)[:,:,None]; f=cv2.GaussianBlur(cv2.morphologyEx(u,cv2.MORPH_OPEN,np.ones((9,31),np.uint8)),(0,0),3); P_.u[y0:]=(u*(1-m)+f*m).astype(np.uint8); return P_
s4._a['b2_hayalet']=_hp()
def hayalet(t,u,n):
    P_=A('b2_hayalet',lambda:Plate('b2_hayalet')); k=u/1.9; sx,sy,r=shake(t,5,.5,3); wf,o=water('b2_hayalet',.70,t,8.,.8)
    q=1-math.exp(-1.35*u); im,d=P_.render(zoom=1.03+.34*q,cx=lerp(.503,.508,q),cy=lerp(.498,.492,q),rot=r,sx=sx,sy=sy,ox=lerp(-20,20,k),z=.10*k,f=.2,warp=wf); im=glint(im,o,.22)
    f1=up(fog(t,W//4,H//4,1.05,26,-4,63)); f2=up(fog(t,W//4,H//4,1.8,-38,-3,71)); Y=P_.my/P_.h; w=np.exp(-((Y-.66)/.13)**2)*.50+np.clip((.70-Y)/.5,0,1)*.16; a=np.clip(w*(.25+.9*f2)*(.65+.5*f1),0,.8)[:,:,None]; im=im*(1-a)+a*np.float32([.33,.335,.275])
    lx,ly=.5135*P_.w,.4405*P_.h; q=(P_.mx-lx)**2+(P_.my-ly)**2; bl=1. if (t*1.25)%1<.62 else .22; g=np.exp(-q/9**2)*2.2+np.exp(-q/105**2)*.55*(.6+.6*f2)+np.exp(-((P_.mx-lx)/16)**2-((P_.my-.93*P_.h)/210)**2)*.30; im+=(g*bl)[:,:,None]*np.float32([.10,.10,1.15])
    im=im*np.float32([1.02,1.,.96]); return finish(im,n,'cold',sat=1.05,con=.26,bloom=.5,thr=.5,vig=.62)
# ------------------------------------------------------------------ 2) rihtim: guvenlik kamerasi
BAS=[(399,196),(399,215),(397,241),(393,257),(389,280),(387,300),(387,327),(381,344),(384,370),(383,394),(385,423),(382,453),(380,485),(375,524),(358,597),(359,622),(358,671),(356,735),(347,800),(340,846),(342,935),(329,1035),(323,1123)]  # 23 denizci
ADAM=(521,915)
def kam(u,name):  # sabit kamera, dijital yakinlasma: (zoom,cx,cy) 768 olcegi
    if name=='liman': k=eio((u-.72)/1.35); return lerp(1.03,1.62,k),lerp(384,458,k),lerp(672,868,k)
    if name=='adam':
        z=[(0.,1.9,500,880),(.62,2.7,516,850),(1.24,3.9,521,826)]; q=[x for x in z if x[0]<=u][-1]; k=1+.05*(u-q[0]); return q[1]*k,q[2],q[3]
    k=eio(u/3.); return lerp(1.38,1.46,k),lerp(452,470,k),lerp(880,894,k)
def pr(c,x,y): z,cx,cy=c; sc=1620/W/z; return W/2+(SX(x)-SX(cx))/sc,H/2+(SY(y)-SY(cy))/sc,z/1.5*K768
def rihtim(c,t,n,bos=0.):
    im0=A('lim_u',lambda:cv2.imread(R+'assets/b2_liman_u.png')); im1=A('lim_b',lambda:cv2.imread(R+'assets/b2_limanbos_u.png')); z,cx,cy=c; sc=1620/W/z; tq=int(t*12)/12; jx,jy=1.1*math.sin(tq*7),1.1*math.sin(tq*9+1)
    M=np.float32([[sc,0,SX(cx)-W/2*sc+jx],[0,sc,SY(cy)-H/2*sc+jy]]); g=lambda s: cv2.warpAffine(s,M,(W,H),flags=(cv2.INTER_LANCZOS4 if z>1.5 else cv2.INTER_AREA)|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    im=g(im1 if bos>=.5 else im0).astype(np.float32)/255
    rain(im,tq,300,5,.085,.05,2300,95,(.95,1.05,.9)); fg=up(fog(tq,W//4,H//4,1.3,20,6,21)); im=im*(1-.12*fg[:,:,None])+.045*fg[:,:,None]*np.float32([.85,1.05,.9]); X,Y=_grid(W,H); im=im*(1+.05*math.sin(t*61))
    return im
def cctv(fr,t,u,kod='KAMERA 03 · ASKERİ RIHTIM',sn=0.):
    fr[::3]=(fr[::3]*.90).astype(np.uint8); y0=int((t*330)%(H+400))-200; dark(fr,max(0,y0),min(H,y0+170),.10) if 0<y0<H-170 else None
    for x,y,a,b in ((44,206,1,1),(W-44,206,-1,1),(44,1836,1,-1),(W-44,1836,-1,-1)): rect(fr,min(x,x+a*70),y-2,70,4,W_,.55); rect(fr,x-2,min(y,y+b*70),4,70,W_,.55)
    s=17467+t+sn; put(fr,kod,64,316,'mono',29,(214,235,220),.88,'l',0,5,.8); put(fr,'%02d:%02d:%02d'%(s//3600,s//60%60,s%60),1016,316,'mono',29,(214,235,220),.88,'r',0,5,.8)
def cerceve(fr,x,y,s,col,a,w=3,h=None):
    h=h or s; L_=max(8,s*.30)
    for ax in (0,1):
        for ay in (0,1):
            px,py=x-s/2+ax*s,y-h/2+ay*h; rect(fr,px-(L_ if ax else 0),py-w/2,L_,w,col,a); rect(fr,px-w/2,py-(L_ if ay else 0),w,L_,col,a)
TS,T24=1.80,2.46    # sayim baslangici, 24. adam
def sayim(t): return int(clamp((t-TS)/(.62)*23,0,23))
def liman(t,u,n):
    c=kam(u,'liman'); im=rihtim(c,t,n); h=hit(t,T24,16,7,9); im=cv2.warpAffine(im,np.float32([[1,0,h[0]],[0,1,h[1]]]),(W,H),borderMode=cv2.BORDER_REFLECT); im=flash(im,u,18,.30)
    fr=finish(im,n,'teal',sat=.80,con=.30,bloom=.42,thr=.55,vig=.6,grain=.10); m=sayim(t)
    for i in range(m):
        x,y,s=pr(c,*BAS[i]); b=(13+(BAS[i][1]-150)/1000*40)*s*1.02; f=clamp((t-TS-i*.62/23)/.10); cerceve(fr,x,y+b*.10,b*(1.6-.6*f),(150,240,185),.85*f*(1-.45*ss(T24,T24+.4,t)),2 if b<60 else 3)
    if t>=T24:
        x,y,s=pr(c,*ADAM); f=eo((t-T24)/.22); cerceve(fr,x,y,132*s*(1.7-.7*f),RD,f,6,268*s*(1.5-.5*f)); put(fr,'24',x+80*s,y-150*s,'big',int(92*s*.62),RD,f,'l',0,8,.85)
    cctv(fr,t,u); q=ss(1.90,2.0,t); hh=1+.22*math.exp(-max(0,t-1.92)*13); dark(fr,350,640,.35); satir(fr,'24 KİŞİ DÖNDÜ',414,900,RD if t>=T24-.45 else W_,q,hh)
    k=24 if t>=T24 else m; put(fr,'KİŞİ',90,1290,'lab',44,(200,225,208),.9,'l',4,7,.8); put(fr,'%02d'%k,86,1318,'big',int(190*(1+.18*math.exp(-max(0,t-T24)*9) if t>=T24 else 1)),RD if k==24 else W_,1.,'l',0,12,.85); return fr
# ------------------------------------------------------------------ 3) o gece: yanan gemi
def batis(t,u,n):
    c=s1.A('gemi',lambda:Clip('gemi')); sx,sy,r=shake(t,8,.8,2); h=hit(t,T0['batis'],14,6,8); k=u/2.5; im=c.render(3+u*24*.63,zoom=1.10+.16*eio(k),cx=.52,cy=.50,rot=r+h[2],sx=sx+h[0],sy=sy+h[1],sharp=.5); im=im*np.float32([.95,.92,.95])*(1-.35*ss(2.1,2.5,u)); im=add(im,s1._em(t,60,11),1.); im=flash(im,u,17,.45)
    fr=finish(im,n,'teal',sat=.98,con=.32,bloom=.5,thr=.6,vig=.7,streak=.4); return fr
# ------------------------------------------------------------------ 4) iki telefon: Washington / Moskova (kurgu liderler)
def yari(name,k,parlak,t,sd,h=956,cx=.5,cy=.485,zk=1.):
    P_=A(name,lambda:Plate(name)); sx,sy,r=shake(t,3.5,.5,sd); im,d=P_.render(zoom=1.5*h/P_.h*(1.052+.055*k)*zk,cx=cx,cy=cy,rot=r,sx=sx,sy=sy,ox=lerp(-13,13,k)*(1 if sd%2 else -1),z=.05*k,f=.45,w=W,h=h)
    f=cv2.resize(fog(t,W//4,h//4,1.4,12,-3,40+sd),(W,h)); im=im*(1-.10*f[:,:,None])+.05*f[:,:,None]; return im*parlak
MO=7.86     # Moskova alttan girer
def lider(t,u,n):
    q=eio((t-MO)/.30); hA=int(round(lerp(1920,956,q)/4)*4); kon=lambda a,b: ss(a-.08,a+.06,t)*(1-ss(b,b+.18,t)); ka,kb=kon(9.06,10.12),kon(10.0,11.10); so=ss(8.9,9.05,t)*(1-ss(11.05,11.2,t)); la=1.-.45*so*(1-ka)-.22*ss(MO,MO+.25,t)*(1-ss(8.9,9.0,t)); lb=1.-.45*so*(1-kb)
    im=np.zeros((H,W,3),np.float32); im[:hA]=yari('b2_abd',u/4.75,la*1.10,t,1,hA,lerp(.475,.5,q),.485,1+.10*math.exp(-u*9))
    if q>0:
        b=yari('b2_rus',(t-MO)/3.4,lb*1.04,t,2); y=hA+8; m=min(956,H-y)
        if m>0: im[y:y+m]=b[:m]
    X,Y=_grid(W,H); im+=np.exp(-np.abs(Y-hA-4)/20)[:,:,None]*np.float32([1.1,.9,.7])*.16*(q>0); im=flash(im,u,18,.30)
    fr=finish(im,n,'neutral',sat=1.02,con=.26,bloom=.42,thr=.55,vig=.55); dark(fr,150,420,.35)
    if q>0: rect(fr,0,hA+1,W,6,(0,0,0),1.)
    e=ka+kb   # ses cizgisi: konusanin rengiyle titresir
    if e>.02:
        xs=np.arange(0,W,6); r=np.random.default_rng(int(t*24)); amp=(26*np.exp(-((xs-540)/300)**2)*e*(.35+.65*r.random(len(xs)))).astype(int); col=(150,196,255) if ka>kb else (255,150,120)
        for x_,a_ in zip(xs,amp): rect(fr,int(x_),960-a_,3,2*a_+2,col,.95)
    if q>=1: dark(fr,720,957,.55)
    else: dark(fr,1180,1560,.50*(1-q))
    s4.cap(fr,64,int(lerp(1290,792,q)),'WASHINGTON','BEYAZ SARAY  ·  20.51',ss(.06,.20,u),bs=int(lerp(124,86,q))); s4.cap(fr,64,hA+44,'MOSKOVA','KREMLİN  ·  04.51',ss(.18,.34,t-MO),bs=86)
    q=ss(9.10,9.22,t); put(fr,'“Onu bize verin.”',540,640,'it',104,W_,q*(.40+.60*max(ka,1-so)),'c',0,12,.95); q=ss(10.03,10.15,t); put(fr,'“Onu bize verin.”',540,1330,'it',104,W_,q,'c',0,12,.95); return fr
# ------------------------------------------------------------------ 5) 24. adam
def piks(fr,s):
    h,w=fr.shape[:2]; return cv2.resize(cv2.resize(fr,(w//s,h//s),interpolation=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_NEAREST)
def adam(t,u,n):
    c=kam(u,'adam'); im=rihtim(c,t,n); fr=finish(im,n,'teal',sat=.78,con=.34,bloom=.35,vig=.8,grain=.13)
    for a in (0.,.62,1.24):
        if a<=u<a+.17: fr=piks(fr,[40,22,12][min(2,int((u-a)/.057))])
    x,y,s=pr(c,*ADAM); b=.7+.3*((t*4)%1<.6); cerceve(fr,x,y-14*s,150*s*.95,RD,b,6,250*s) if u<1.24 else cerceve(fr,x,pr(c,521,823)[1],96*s,RD,b,6,112*s)
    cctv(fr,t,u); dark(fr,1300,1640,.50); put(fr,'24. KİŞİ',64,372,'big',118,RD,1.,'l',1,12,.9); put(fr,'KİMLİK: BİLİNMİYOR',68,502,'mono',40,W_,.95*(1 if (t*3)%1<.75 else .35),'l',0,8,.9); return fr
def yirt(fr,a,sd):  # goruntu yirtilmasi
    if a<=0: return fr
    r=np.random.default_rng(sd); o=fr.copy(); y=0
    while y<H:
        h=int(r.integers(14,120)); s=int(r.normal(0,150)*a*(r.random()<.65)); o[y:y+h]=np.roll(fr[y:y+h],s,1); y+=h
    s=int(26*a); o[:,:,2]=np.roll(o[:,:,2],s,1); o[:,:,0]=np.roll(o[:,:,0],-s,1); nz=r.integers(0,255,(H//6,W//6),np.uint8); nz=cv2.resize(nz,(W,H),interpolation=cv2.INTER_NEAREST)[:,:,None]; return cv2.addWeighted(o,1-.42*a,np.repeat(nz,3,2),.42*a,0)
KAY=15.04
def bos(t,u,n):
    c=kam(u,'bos'); g=0. if t<KAY else 1.; im=rihtim(c,t,n,g); im*=(1-.65*math.exp(-abs(t-KAY-.03)*30)); fr=finish(im,n,'teal',sat=.80,con=.30,bloom=.40,vig=.65,grain=.11); x,y,s=pr(c,*ADAM)
    if g<.5: cerceve(fr,x,y,132*s,RD,1.,6,268*s); put(fr,'24',x+80*s,y-150*s,'big',int(92*s*.62),RD,1.,'l',0,8,.85)
    else:
        b=1. if ((t-KAY)*5)%1<.55 else .15; cerceve(fr,x,y,132*s,RD,b,6,268*s); put(fr,'HEDEF KAYIP',x,y-30*s,'subb',int(34*s),RD,b,'c',1,9,.9)
    cctv(fr,t,u,sn=68.); a=max(0,1-abs(t-KAY)/.20); return yirt(fr,a**.7,n) if a>0 else fr
# ------------------------------------------------------------------ 6) annenin kapisi
def ayak(im,P_,t,g=1.):  # kapinin ardindaki iki ayagin golgesi
    x,y=P_.mx/P_.w,P_.my/P_.h; w=.0035*math.sin(t*1.7)+.002*math.sin(t*4.1); m=0
    for x0 in (.300+w,.366+w*.6):
        v=np.clip((y-.806)/.11,0,1); cx=x0+(x0-.47)*.55*v; wd=.0165+.020*v; m=np.maximum(m,np.exp(-((x-cx)/wd)**4)*(y>.806)*np.clip((y-.806)/.004,0,1)*(1-v)**.55) if not np.isscalar(m) else np.exp(-((x-cx)/wd)**4)*(y>.806)*np.clip((y-.806)/.004,0,1)*(1-v)**.55
    return im*(1-(m*.90*g))[:,:,None]
def koridor(t,u,n,z0,z1,cx,cy,sure,isik=1.):
    P_=A('b2_kapi',lambda:Plate('b2_kapi')); k=eio(.08+.9*u/sure); sx,sy,r=shake(t,4,.5,31); im,d=P_.render(zoom=lerp(z0,z1,k),cx=cx,cy=cy,rot=r,sx=sx,sy=sy,ox=lerp(-10,10,k),z=.07*k,f=.35); im=im*1.38; im=ayak(im,P_,t); vz=sum(math.exp(-(t-v)*16)*(t>=v) for v in VUR); x,y=P_.mx/P_.w,P_.my/P_.h
    s=np.exp(-((y-.812)/.03)**2)*np.exp(-((x-.45)/.30)**4); im+=(s*(.05+.03*math.sin(t*13)+.12*vz))[:,:,None]*np.float32([1.05,1.,.9]); f=up(fog(t,W//4,H//4,1.3,9,-4,52)); w=np.clip((y-.35)/.5,0,1); im+=(f*w*.030)[:,:,None]*np.float32([1.1,1.,.85]); pq=((x-.4665)**2+((y-.395)*1.778)**2); im+=(np.exp(-pq/.0075**2)*.5+np.exp(-pq/.035**2)*.10*(.8+.4*f))[:,:,None]*np.float32([1.,1.,.95])*(1-.85*0)
    return im*isik,P_
def kapi(t,u,n):
    h=np.sum([hit(t,v,20 if i<2 else 30,10,12) for i,v in enumerate(VUR)],0); im,P_=koridor(t,u,n,1.02,1.20,.485,.505,3.25); im=cv2.warpAffine(im.astype(np.float32),np.float32([[1,h[2]*6,h[0]*.55],[-h[2]*6,1,h[1]*.75]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    q=[]; r=np.random.default_rng(8)   # vurusta kapidan dokulen toz
    for v in VUR:
        if t>v:
            for i in range(46): a=t-v; x0=230+r.random()*560; y0=430+r.random()*60; sp=60+r.random()*170; y=y0+sp*a+130*a*a; e=max(0,1-a/1.5)*(.2+.6*r.random()); q.append((x0+22*math.sin(a*3+i),y,1.5,3+sp*.02,1.+1.3*r.random(),.55*e,.52*e,.48*e))
        else: r.random(46*4)
    im=np.ascontiguousarray(im.astype(np.float32)); streaks(im,q); im*=ss(-.02,.14,u); fr=finish(im,n,'cold',sat=.98,con=.24,bloom=.45,thr=.5,vig=.72,grain=.07); q=ss(.10,.30,u)*(1-ss(1.30,1.45,u)); s4.cap(fr,64,360,'05.41','ANNESİNİN EVİ',q); return fr
# ------------------------------------------------------------------ 7) telefon: gelen arama OGLUM
def ekran(q):
    f=A('foto',lambda:cv2.imread(R+'assets/b2_foto_u.png')); s=np.zeros((1900,900,3),np.uint8); yy=np.linspace(0,1,1900)[:,None,None]; bg=cv2.GaussianBlur(cv2.resize(f[:, 360:1260],(225,475)),(0,0),16); bg=cv2.resize(bg,(900,1900),interpolation=cv2.INTER_CUBIC); s[:]=(bg*(.34-.16*yy)).astype(np.uint8)
    put(s,'05:41',70,42,'subb',54,W_,.95); rect(s,742,60,76,34,W_,.25); rect(s,746,64,16,26,(255,96,82),1.); put(s,'gelen arama',450,190,'lab',58,(205,216,224),1.,'c',1); put(s,'OĞLUM',450,258,'subb',200,W_,1.,'c',2)
    for i in range(3): a=((q+i/3)%1); lay=s.copy(); cv2.circle(lay,(450,880),int(320+a*120),(190,180,165),5,cv2.LINE_AA); s=cv2.addWeighted(lay,(1-a)*.7,s,1-(1-a)*.7,0)
    p=cv2.resize(f[20:1200,220:1400],(640,640),interpolation=cv2.INTER_AREA); m=np.zeros((640,640),np.uint8); cv2.circle(m,(320,320),318,255,-1,cv2.LINE_AA); m=m.astype(np.float32)[:,:,None]/255; s[560:1200,130:770]=(s[560:1200,130:770]*(1-m)+p*m).astype(np.uint8); cv2.circle(s,(450,880),319,(235,235,235),6,cv2.LINE_AA)
    for x,c in ((210,(58,58,232)),(690,(94,196,58))): cv2.circle(s,(x,1540),104,c,-1,cv2.LINE_AA)
    B=np.array([(-50,16),(-50,-6),(-30,-24),(30,-24),(50,-6),(50,16),(26,16),(22,0),(-22,0),(-26,16)],float)*1.05
    for x,a_ in ((210,0.),(690,-2.25)): M=np.array([[math.cos(a_),-math.sin(a_)],[math.sin(a_),math.cos(a_)]]); cv2.fillPoly(s,[np.round((B@M.T+[x,1540])*8).astype(np.int32)],W_,cv2.LINE_AA,3)
    put(s,'Reddet',210,1672,'lab',46,(205,214,220),1.,'c'); put(s,'Yanıtla',690,1672,'lab',46,(205,214,220),1.,'c'); return s
def tel(t,u,n):
    eski=s5.phone_ui; s5.phone_ui=ekran
    try: return s5.s_telefon(60.55+u+.05,u+.05,n)
    finally: s5.phone_ui=eski
def anne(t,u,n):
    c=s1.A('anne',lambda:Clip('anne')); k=eio(.05+.9*u/3.); sx,sy,r=shake(t,5,.6,21); im=c.render(2+u*24*.42,zoom=1.30+.42*k,cx=.53,cy=.325-.015*k,rot=r,sx=sx,sy=sy,sharp=.6); fl=.90+.08*math.sin(u*7)+.05*math.sin(u*19); im=im*np.float32([fl*1.05,fl,fl*.94])*.95; return finish(im,n,'cold',sat=.98,con=.32,bloom=.28,vig=.9,grain=.07)
# ------------------------------------------------------------------ 8) kapi gozu
MC=(811,701); MR=735.   # mercek merkezi ve yaricapi (kaynak)
FOT0,FOT1,YAK=25.50,25.88,25.88
def mercek(t,u,n):
    if FOT0<=t<FOT1:   # gunesli fotograf: ayni gozler ayni yerde
        f=A('foto',lambda:cv2.imread(R+'assets/b2_foto_u.png')); v=(t-FOT0)/(FOT1-FOT0); s=1.62+.05*v; M=np.float32([[s,0,540-812*s],[0,s,800-610*s]]); im=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255; Y=_grid(W,H)[1]; b=np.clip((800+(1405-610)*s-Y)/160,0,1)[:,:,None]; im=im*b+np.float32([.16,.09,.05])*(1-b); im=im*np.float32([.80,.70,.62]); im=flash(im,t-FOT0,16,.45); fr=finish(im,n,'neutral',sat=1.,con=.12,bloom=.16,thr=.8,vig=.55); dark(fr,150,420,.35); return fr
    m=A('mer',lambda:cv2.imread(R+'assets/b2_mercek_u.png')); X,Y=_grid(W,H); cy0=850; ya=t>=YAK; p=eo(u/.55,3); s=lerp(.16,.735,p); bw=1+.006*math.sin(t*2.1); sx,sy,r=shake(t,6,.7,44)
    M=np.float32([[s*bw,0,540+sx-MC[0]*s*bw],[0,s*bw,cy0+sy-MC[1]*s*bw]]); im=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_AREA if s<.9 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT).astype(np.float32)/255
    if ya:   # isik gidip geldi: artik cok daha yakin
        v=t-YAK; q=s*(1.50+.10*eo(v/1.)); fx_,fy_=874,560; M=np.float32([[q,0,540+sx-fx_*q],[0,q,cy0-30+sy-fy_*q]]); y=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255; rr=np.hypot(X-540-sx,Y-cy0-sy); k=np.clip((MR*s*.965-rr)/16,0,1)[:,:,None]; im=im*(1-k)+y*k*np.float32([1.,1.,1.])*(1-.35*np.clip(rr/(MR*s),0,1)**3)[:,:,None]
    if p<1: im=cv2.GaussianBlur(im,(0,0),.3+14*(1-p)**1.5) if p<.985 else im
    fl=1-.75*(FOT0-.10<=t<FOT0); fl*=.93+.07*math.sin(t*37)*(math.sin(t*3.1)>-.3); im=im*fl*1.12
    if ya: h=math.exp(-(t-YAK)*7); im=im*(1+.5*h)
    rr=np.hypot(X-540-sx,(Y-cy0-sy)); R1=678*s; k=np.clip((R1-rr)/(3+14*s),0,1); im=im*(k*(1-.55*np.clip((rr/R1-.80)/.20,0,1)**2))[:,:,None]
    # damlayan su
    if p>.8:
        r_=np.random.default_rng(4); q=[]
        for i in range(26): a=(r_.random()+t*(.5+.5*r_.random()))%1; x=430+r_.random()*250; y=560+a*a*640; e=.30*math.sin(math.pi*a); q.append((x,y,0,14+26*a,1.3,e*1.05,e,e*.9))
        im=np.ascontiguousarray(im.astype(np.float32)); streaks(im,q)
    an=np.arctan2(Y-cy0,X-540); g=(np.exp(-((rr-R1*1.028)/7)**2)*(.10+.30*np.clip(np.cos(an+2.2),0,1)**3+.16*np.clip(np.cos(an-.8),0,1)**4)+np.exp(-((rr-R1*1.075)/16)**2)*.045)*p; im+=g[:,:,None]*np.float32([.55,.78,.95]); im=np.maximum(im,0); hh=hit(t,YAK,22,7,11); im=cv2.warpAffine(im.astype(np.float32),np.float32([[1,0,hh[0]*.6],[0,1,hh[1]*.6]]),(W,H)); return finish(im,n,'cold',sat=.98,con=.24,bloom=.42,thr=.5,vig=.35,grain=.075)
# ------------------------------------------------------------------ 9) karar
def secenek(fr,x,y,let,ttl,alt,col,a,w=864):
    if a<=0: return
    a=min(1.,a); k=eo(a); x=x-70*(1-k); h=128; rect(fr,x,y,w,h,(8,11,15),.72*a); rect(fr,x,y,128,h,col,.98*a); put(fr,let,x+64,y-20,'big',146,W_,a,'c',0,4,.35); put(fr,ttl,x+154,y+8,'big',96,W_,a,'l',1,6,.6); xx=x+154+font('big',96).getlength(ttl)+26; put(fr,alt,xx,y+38,'sub',47,(228,235,240),a,'l',.4,6,.6)
def karar(t,u,n):
    im,P_=koridor(t,u,n,1.16,1.34,.470,.500,3.6); im=im*(.86+.10*math.exp(-(t%1)*5)); im=flash(im,u,16,.22); fr=finish(im,n,'cold',sat=.98,con=.26,bloom=.45,thr=.5,vig=.8,grain=.07); dark(fr,350,640,.45); dark(fr,1020,1600,.45); q=ss(.10,.24,u); satir(fr,'KAPIYI AÇSIN MI?',446,900,W_,q,1+.10*math.exp(-u*10))
    secenek(fr,108,1130,'A','AÇ','kim olduğunu öğrenirsin',KR,(u-.62)/.25); secenek(fr,108,1282,'B','AÇMA','anne güvende, adam kaçar',MV,(u-.86)/.25); return fr
# ------------------------------------------------------------------ 10) kol kendi kendine iner
def kol(t,u,n):
    if t>=SIYAH: return np.zeros((H,W,3),np.uint8)
    z=A('kol',lambda:dict(np.load(R+'b2/kol.npz'))); d=eio((u-.12)/.62)*31+1.0*math.sin(t*47)*(.12<u<.74); px,py=z['piv']; M=cv2.getRotationMatrix2D((float(px),float(py)),-d,1.); h,w=z['a'].shape; al=cv2.warpAffine(z['a'],M,(w,h),flags=cv2.INTER_CUBIC).astype(np.float32)/255; kl=cv2.warpAffine(z['kol'],M,(w,h),flags=cv2.INTER_CUBIC).astype(np.float32); b=z['b'].astype(np.float32); sh=cv2.GaussianBlur(np.roll(np.roll(al,52,0),10,1),(0,0),4)*.62; b=b*(1-sh*(1-al))[:,:,None]; im=(b*(1-al[:,:,None])+kl*al[:,:,None])/255
    s=lerp(2.05,2.35,eio(.1+u)); sx,sy,r=shake(t,5,.8,61); hh=np.sum([hit(t,T0['kol']+v,g_,11,17) for v,g_ in ((.74,12),(.88,8))],0); cx,cy=px+78,py-14; M=np.float32([[s,0,540-cx*s+sx+hh[0]],[0,s,960-cy*s+sy+hh[1]]]); im=cv2.warpAffine(im.astype(np.float32),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)*1.9; X,Y=_grid(W,H); v=np.exp(-(((X-500)/520)**2+((Y-930)/760)**2)); im=im*(.30+.90*v)[:,:,None]; bl=cv2.GaussianBlur(im,(0,0),7); k=np.clip((np.abs(Y-940)-430)/420,0,1)[:,:,None]; im=im*(1-k)+bl*k; return finish(im,n,'cold',sat=1.,con=.26,bloom=.45,thr=.5,vig=.8,grain=.08)
# ------------------------------------------------------------------ ust serit, alt yazi
def ust(fr,t):
    if t>=SIYAH: return
    b=.45+.55*((t%1)<.55); o=np.zeros((20,20,4),np.float32); yy,xx=np.mgrid[0:20,0:20]; m=np.clip(8.5-np.hypot(xx-9.5,yy-9.5),0,1).astype(np.float32); o[:,:,2]=m*236; o[:,:,1]=m*54; o[:,:,0]=m*48; o[:,:,3]=m; blit(fr,o,62,261,.92*b); put(fr,'SİMÜLASYON',92,250,'subb',33,W_,.92,'l',3,5,.75); put(fr,'KOMUTA SENDE · 2. BÖLÜM',1018,250,'lab',33,(235,240,244),.88,'r',2,5,.75)
    if t<T0['karar']: return
    left=max(0,math.ceil(SIYAH-t-1e-6)); s='00:%02d'%left; z=int(104*(1+.16*math.exp(-((t-SIYAH)%1)*10))); f=font('big',z); cw=max(f.getlength(c) for c in '0123456789')+3; co=f.getlength(':')+8; x=540-(4*cw+co)/2; y=366-z*.60
    for c in s: w=co if c==':' else cw; put(fr,c,x+w/2,y-(z*.05 if c==':' else 0),'big',z,RD,1.,'c',0,10,.85); x+=w
def L(a,b,*rows,y=1390,it=False,sz=74): return dict(a=a,b=b,y=y,rows=rows,it=it,sz=sz)
SUB=[L(4.08,6.46,[('Üstelik',at(2,3.72),W_),('o',at(2,4.08),W_),('gemi,',at(2,4.30),AC)],[('bu',at(2,4.64),W_),('gece',at(2,4.90),W_),('batmıştı.',at(2,5.14),RD)],y=1350,sz=84),
 L(11.34,13.46,[('İki',at(7,9.15),W_),('düşman,',at(7,9.38),AC)],[('aynı',at(7,9.96),W_),('adamı',at(7,10.20),RD),('istiyor.',at(7,10.58),W_)],y=1350,sz=84),
 L(13.58,15.10,[('Ama',at(8,11.45),W_),('yirmi',at(8,11.66),RD),('dördüncü',at(8,11.95),RD),('adam…',at(8,12.38),RD)],y=1400,sz=80),
 L(15.20,16.46,[('artık',at(9,13.16),W_),('limanda',at(9,13.42),AC),('değil.',at(9,13.88),W_)],y=1400,sz=92),
 L(17.95,19.70,[('“Anne…',at(10,3.84),W_),('ben',at(10,4.80),AC),('geldim.”',at(10,5.03),AC)],y=1350,it=True,sz=92),
 L(20.84,22.52,[('“Anne…',at(11,.10),W_),('kapıyı',at(11,.60),W_),('açma.',at(11,1.24),RD)],y=1390,it=True,sz=92),
 L(22.54,23.72,[('Gelen',at(11,1.77),W_),('ben',at(11,2.20),W_),('değilim.”',at(11,2.44),RD)],y=1390,it=True,sz=92),
 L(24.12,26.72,[('“Oğlum…',at(12,.17),W_),('kapıdaki',at(12,.62),W_),('sensin.”',at(12,1.86),RD)],y=1440,it=True,sz=92)]
def subs(fr,t):
    for s in SUB:
        if not s['a']<=t<s['b']: continue
        k='it' if s['it'] else 'subb'; f=font(k,s['sz']); sp=f.getlength(' ')*1.1; o=1-ss(s['b']-.08,s['b'],t); y=s['y']
        for r in s['rows']:
            ws=[f.getlength(w) for w,_,_ in r]; x=540-(sum(ws)+sp*(len(r)-1))/2
            for (w,a,c),wd in zip(r,ws): q=ss(a-.05,a+.07,t); put(fr,w,x,y+8*(1-q),k,s['sz'],c,q*o,'l',0,11,.95); x+=wd+sp
            y+=int(s['sz']*1.10)
def frame(n):
    t=n/FPS; k=[q for q in ORD if T0[q]<=t+1e-6][-1]; u=t-T0[k]; fr=globals()[k](t,u,n)
    if k=='hayalet': dark(fr,350,650,.42); satir(fr,'23 DENİZCİ GİTTİ',414,930,W_,1.,1+.05*math.exp(-t*9))
    elif k=='batis': dark(fr,1290,1600,.5); s4.cap(fr,64,360,'03.47','BİR SAAT ÖNCE',ss(.08,.24,u))
    elif k in ('bos','tel','anne','mercek','kapi'): dark(fr,1300,1620,.42)
    if k!='lider': subs(fr,t)
    ust(fr,t); return fr
if __name__=='__main__':
    import time
    for a in sys.argv[1:]: s=time.time(); f=frame(int(round(float(a)*FPS))); cv2.imwrite(f'/home/claude/ww3/b2/bak/{float(a):05.2f}.png',f); print(a,round(time.time()-s,1),flush=True)
