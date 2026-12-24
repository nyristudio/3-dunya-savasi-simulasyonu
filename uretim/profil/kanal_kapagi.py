# YouTube kanal kapagi: profil fotografiyla ayni sahne, 2560x1440. Yazilar ortadaki 1546x423 guvenli alanda.
import sys; sys.path.insert(0,'/home/claude/ww3/engine')
import cv2, numpy as np, os
os.chdir('/home/claude/ww3'); WW,HH=2560,1440; f32=np.float32; rng=np.random.default_rng(1923)
def G(a,s):
    if s<14: return cv2.GaussianBlur(a,(0,0),s)
    q=4 if s<60 else 12; b=cv2.resize(a,(WW//q,HH//q),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(b,(0,0),s/q); return cv2.resize(b,(WW,HH),interpolation=cv2.INTER_CUBIC)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
X,Y=np.meshgrid(np.arange(WW,dtype=f32),np.arange(HH,dtype=f32)); SC=.252
P=dict(cx=1339+(890-1080)*SC,cy=530+742*SC,R=742*SC,oran=.8,kay=.25,sx=1339+(1806-1080)*SC,sy=530+742*SC,sr=176*SC,masa=530+(1652-163)*SC,kx=1339+(1082-1080)*SC,olc=SC)
P.update({k:float(v) for k,v in (a.split('=') for a in sys.argv[2:])})
# --- amblem: isaretli uzaklik (negatif = ic)
R=P['R']; d1=np.hypot(X-P['cx'],Y-P['cy'])-R; d2=np.hypot(X-P['cx']-R*P['kay'],Y-P['cy'])-R*P['oran']; ay=np.maximum(d1,-d2)
def yildiz(cx,cy,r,rot):
    a=np.pi/5; p=[(cx+(r if k%2==0 else r*.381966)*np.cos(rot+k*a),cy+(r if k%2==0 else r*.381966)*np.sin(rot+k*a)) for k in range(10)]
    d=np.full((HH,WW),1e9,f32); s=np.zeros((HH,WW),bool)
    for i in range(10):
        (ax,ay_),(bx,by)=p[i],p[(i+1)%10]; ex,ey=bx-ax,by-ay_; t=np.clip(((X-ax)*ex+(Y-ay_)*ey)/(ex*ex+ey*ey),0,1); d=np.minimum(d,np.hypot(X-ax-t*ex,Y-ay_-t*ey))
        s^=((ay_>Y)!=(by>Y))&(X<(bx-ax)*(Y-ay_)/(by-ay_+1e-9)+ax)
    return np.where(s,-d,d).astype(f32)
yl=yildiz(P['sx'],P['sy'],P['sr'],np.pi); amb=np.minimum(ay,yl).astype(f32)   # bayraktaki gibi bir uc aya bakar
yuz=np.clip(.5-amb/1.6,0,1); dis=cv2.distanceTransform((yuz<.5).astype(np.uint8),cv2.DIST_L2,5).astype(f32); govde=np.maximum(yuz,np.clip(.5-(dis-2.2)/1.4,0,1))
# --- duvar: beton
def gur(ol,s0,dus=.55):
    a=np.zeros((HH,WW),f32); g=1
    for i in range(ol):
        z=s0/2**i; a+=g*cv2.resize(rng.standard_normal((max(2,int(HH/z)+2),max(2,int(WW/z)+2))).astype(f32),(WW,HH),interpolation=cv2.INTER_CUBIC); g*=dus
    return a/a.std()
bet=1+.12*gur(5,700)+.05*gur(3,46)+.028*rng.standard_normal((HH,WW)).astype(f32)
dik=cv2.resize(rng.standard_normal((6,280)).astype(f32),(WW,HH),interpolation=cv2.INTER_CUBIC); bet*=1+.018*dik               # akinti izleri
for x in (300,790,1770,2260): bet*=1-.42*np.exp(-((X-x)/3.2)**2)+.10*np.exp(-((X-x-7)/4)**2)                                          # kalip derzleri
for y in (300,1130): bet*=1-.36*np.exp(-((Y-y)/3.0)**2)+.08*np.exp(-((Y-y-7)/4)**2)
E_=yuz; ist=.62*G(govde,14)+.95*G(govde,46)+1.6*G(govde,150)+1.6*G(govde,330); vig=np.exp(-((np.hypot((X-1280)/1.5,(Y-700))/760)**2.6))
KIR=np.array([.020,.012,1.0],f32)*np.array([1,1,1],f32)   # BGR: bayrak kirmizisi
yay=.27*np.exp(-((X-1280)/1250)**2-((Y-640)/620)**2)+.20*np.exp(-((X-1280)/2100)**2-((Y-560)/900)**2); duvar=(bet*(ist*.80*(.4+.6*vig)+yay))[:,:,None]*np.array([.060,.030,.92],f32)
sicak=(bet*G(govde,8)*.30)[:,:,None]*np.array([.20,.24,1.0],f32); duvar+=sicak
im=duvar
# amblem golgesi ve yan yuzu, sonra isikli yuz
im=im*(1-govde)[:,:,None]+govde[:,:,None]*np.array([.035,.03,.34],f32)
ic=np.where(yl<ay,np.clip(-yl/8,0,1),np.clip(-ay/18,0,1)).astype(f32); yp=(1.02+.62*ic)*(1+.045*gur(3,520)); ren=f32([.86,.93,1.05])[None,None]*(1-ic[:,:,None])+f32([.97,.985,1.0])[None,None]*ic[:,:,None]; im=im*(1-yuz)[:,:,None]+(yuz*yp)[:,:,None]*ren
im=cv2.GaussianBlur(im,(0,0),P.get('odak',1.1)).astype(f32)   # arka plan hafif netsiz, koltuk net
# --- koltuk
s=cv2.imread('profil/koltuk12.png').astype(f32)/255; h,w=s.shape[:2]
sol=[(472,153),(462,163),(400,165),(348,169),(326,178),(314,200),(306,250),(298,330),(291,420),(284,520),(276,620),(267,730),(260,830),(254,930),(249,1040),(244,1140)]
sag=[(980,153),(990,160),(1060,166),(1108,173),(1126,183),(1135,205),(1141,250),(1149,330),(1157,420),(1165,520),(1173,620),(1182,730),(1189,830),(1194,930),(1198,1040),(1201,1140)]
ust=[(600,147),(720,144.5),(850,147)]
from scipy.interpolate import splprep,splev
def yumusa(p,n=400): p=np.array(p,float); t,_=splprep(p.T,s=len(p)*1.2,k=3); return np.array(splev(np.linspace(0,1,n),t)).T
kon=np.vstack([yumusa(sol)[::-1],np.array(ust),yumusa(sag)])
m=np.zeros((h,w),np.uint8); SH=4; cv2.fillPoly(m,[np.round(kon*2**SH).astype(np.int32)],255,cv2.LINE_AA,SH)
kol=np.zeros_like(m)
for kp in ([(118,1140),(120,1108),(131,1080),(153,1061),(182,1053),(300,1053),(300,1140)],[(1150,1140),(1150,1053),(1270,1053),(1294,1061),(1311,1082),(1321,1110),(1324,1140)]):
    q=np.zeros_like(m); cv2.fillPoly(q,[np.array(kp,np.int32)],255); q=cv2.GaussianBlur(q,(0,0),6); kol=np.maximum(kol,np.clip((q.astype(f32)-110)*9,0,255).astype(np.uint8))
kol[1132:]=0; kol=cv2.GaussianBlur(kol,(0,0),1.1)
m[1132:]=0; m=cv2.GaussianBlur(m,(0,0),1.1)
o=P['olc']; M=np.float32([[o,0,P['kx']-723*o],[0,o,P['masa']-1130*o]]); war=lambda a,b=cv2.BORDER_CONSTANT: cv2.warpAffine(cv2.GaussianBlur(a,(0,0),1.5),M,(WW,HH),flags=cv2.INTER_AREA,borderMode=b)
A=np.clip(war(m.astype(f32)/255),0,1); S=np.clip(war(s,cv2.BORDER_REPLICATE),0,1)
g=S@f32([.2,.55,.25]); g=np.clip((g-.012)/.30,0,1.6)            # deri: yalnizca isik-golge bilgisi
ince=g-G(g,3); g=np.clip(g+.55*ince,0,2)
AK=np.clip(war(kol.astype(f32)/255),0,1)*(1-A)
deri=1+.020*gur(2,6,.7)*ss(.03,.3,g)
def sinirlar(a):
    v=a>.5; r=v.any(1); xl=np.where(r,v.argmax(1),9e4).astype(f32); xr=np.where(r,WW-1-v[:,::-1].argmax(1),-9e4).astype(f32); c=v.any(0); yt=np.where(c,v.argmax(0),9e4).astype(f32); return xl[:,None],xr[:,None],yt[None,:]
def isikla(a,g,rg):
    xl,xr,yt=sinirlar(a); L,Rr,T=np.clip(X-xl,0,None),np.clip(xr-X,0,None),np.clip(Y-yt,0,None)
    mod=.35+.85*np.clip(g,0,1.2); yy=np.clip((Y-(P['masa']-985*o))/(985*o),0,1); asa=1-.45*yy
    sl=(1.35*np.exp(-(L/2.0)**1.3)+.36*np.exp(-(L/8)**1.2)+.10*np.exp(-(L/23)))*asa
    sr=(.80*np.exp(-(Rr/1.8)**1.3)+.20*np.exp(-(Rr/7)**1.2)+.07*np.exp(-(Rr/20)))*asa
    tp=1.25*np.exp(-(T/1.9)**1.3)+.34*np.exp(-(T/8)**1.2)
    on=g**1.38*(.84*np.exp(-(yy/.40)**1.6)+.125)                      # tepeden inen soguk isik
    kr=g**1.15*(.030+.21*np.exp(-(L/33)**1.3)+.13*np.exp(-(Rr/29)**1.3))   # duvardan seken kirmizi
    K=(on*deri)[:,:,None]*f32([.98,.86,.72])*.62+(kr*deri)[:,:,None]*f32([.05,.04,.95])*.80
    K+=((sl+sr)*mod*rg)[:,:,None]*f32([.34,.42,1.10])+(tp*mod*rg)[:,:,None]*f32([1.06,.98,.92]); return K+f32([.006,.005,.010])
im=im*(1-AK)[:,:,None]+isikla(AK,g*.55,.38)*AK[:,:,None]; im=im*(1-A)[:,:,None]+isikla(A,g,1.)*A[:,:,None]
# --- pus ve isik huzmeleri (koltuk isigi keser)
q=2; kay=cv2.resize(yuz*(1-A)*(1-AK),(WW//q,HH//q),interpolation=cv2.INTER_AREA); huz=np.zeros_like(kay); c=(P['kx']/q,P['cy']/q)
for i in range(48):
    z=1+.75*(i/47)**1.2; huz+=cv2.warpAffine(kay,np.float32([[z,0,c[0]*(1-z)],[0,z,c[1]*(1-z)]]),(WW//q,HH//q))*(1-i/52)
huz=cv2.resize(cv2.GaussianBlur(huz/24,(0,0),1.6),(WW,HH),interpolation=cv2.INTER_CUBIC); pus=.75+.25*np.clip(gur(4,900,.6),-2,2)
im+=(huz*pus*.085)[:,:,None]*f32([.30,.26,1.0])+(G(yuz,90)*pus*.10)[:,:,None]*f32([.16,.12,1.0])
# --- masa: koyu cila, yukarinin yansimasi
my=int(P['masa']); al=HH-my; src=im[max(0,my-al):my][::-1]; yan=src.copy(); t=np.linspace(0,1,al)[:,None]
b1,b2,b3=(cv2.GaussianBlur(src,(0,0),sigmaX=a,sigmaY=b) for a,b in ((1.5,3),(6,12),(18,34)))
w1=1-ss(0,.22,t); w3=ss(.18,.75,t); w2=1-w1-w3; yan=b1*w1[:,:,None]+b2*w2[:,:,None]+b3*w3[:,:,None]
cila=1+.05*cv2.resize(rng.standard_normal((9,16)).astype(f32),(WW,al),interpolation=cv2.INTER_CUBIC)
ref=np.minimum(yan,1.25)*((.40*np.exp(-t*1.25)+.09)*cila)[:,:,None]*f32([.26,.24,1.0]); ref+=f32([.010,.008,.026])*(1-.5*t)[:,:,None]
im[my:]=ref; kn=np.exp(-((Y-my-1)/1.4)**2)*(.18+.82*np.clip(G(ist,90),0,1.2)); im+=kn[:,:,None]*f32([.26,.28,.80])*.62; im-=np.exp(-((Y-my+3)/2.2)**2)[:,:,None]*im*.55
# --- film sonu
br=np.clip(im-.95,0,None); im+=G(br,5)*.30+G(br,20)*.34
im*=(1-.62*ss(.55,1.15,np.hypot((X-1280)/1280,(Y-700)/900)))[:,:,None]
im=np.clip(im,0,None); im=1-np.exp(-im*1.55); im=np.clip(im,0,1); im=im*(1-.22)+.22*(im*im*(3-2*im)); im=np.clip(im*1.055,0,1)
from PIL import Image,ImageDraw,ImageFont
from fx import font
def yaz(t,x,y,k,sz,col,al_='l',ls=0,g=1.):
    f=font(k,sz); w=sum(f.getlength(c)+ls for c in t)-ls; x=x-w if al_=='r' else x-w/2 if al_=='c' else x; L_=Image.new('L',(WW,HH),0); D=ImageDraw.Draw(L_); cx=x
    for c in t: D.text((cx,y),c,font=f,fill=255); cx+=f.getlength(c)+ls
    m=np.asarray(L_).astype(f32)/255; sh=np.clip(G(m,10)*1.5,0,1)*.62; return m*g,sh,np.array(col[::-1],f32)/255,w
KATMAN=[yaz('KOMUTA',1071,634,'big',150,(255,255,255),'r',2),yaz('SENDE',1609,634,'big',150,(255,255,255),'l',2),yaz('3. DÜNYA SAVAŞI',1069,802,'subb',46,(255,214,150),'r',4),yaz('SİMÜLASYONU',1612,802,'subb',46,(255,214,150),'l',4)]
for m_,sh,col,w in KATMAN: im=im*(1-sh)[:,:,None]; print('yazi genisligi',round(w))
for m_,sh,col,w in KATMAN: im=im*(1-m_)[:,:,None]+m_[:,:,None]*col
o_=im+rng.standard_normal((HH,WW,1)).astype(f32)*.006; o_=(np.clip(o_,0,1)*255).round().astype(np.uint8); cv2.imwrite(sys.argv[1],o_,[cv2.IMWRITE_JPEG_QUALITY,95])
