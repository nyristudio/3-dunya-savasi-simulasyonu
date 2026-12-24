from fx import *
from tl import S
_a={}
def A(k,fn):
    if k not in _a: _a[k]=fn()
    return _a[k]
def shifted(M,dx,dy): return M
# ---- S1: anne, son sesli mesaj
import wave
def voice_env():
    import subprocess
    r=subprocess.run(['ffmpeg','-v','error','-i',R+'audio/ogul.mp3','-f','f32le','-ac','1','-ar','8000','-'],capture_output=True); x=np.abs(np.frombuffer(r.stdout,np.float32)); h=200
    e=np.array([x[i:i+h].mean() for i in range(0,len(x)-h,h)]); return e/e.max()   # 40 Hz
def wavebar(fr,t,x0,y0,w,h,played,a=1.,n=46,seed=5):
    e=A('venv',voice_env); r=np.random.default_rng(seed)
    for i in range(n):
        q=i/n; v=e[min(len(e)-1,int(q*2.75*40))]; hh=max(5,h*(.10+.95*v**.7)); xx=x0+w*q; on=q<played
        rect(fr,xx,y0-hh/2,w/n*.55,hh,(255,255,255) if on else (150,160,170),a*(1. if on else .45))
def s_anne(t,u,n):
    c=A('anne',lambda:Clip('anne')); sx,sy,r=shake(t,5,.5,1); k=eio(u/3.2)
    im=c.render(4+u*24*.97,zoom=1.02+.075*k,cx=.5,cy=.47-.012*k,rot=r*.5,sx=sx,sy=sy,sharp=.45)
    fl=1+.05*math.sin(u*9)+.03*math.sin(u*23); im=im*np.float32([fl,fl**.7,fl**.5])
    fr=finish(im,n,'cold',sat=1.02,con=.30,bloom=.28,vig=.75,grain=.06)
    dark(fr,1180,1700,.55); a=ss(0,.12,u) if n>2 else 1.
    return fr
def s_anne_ui(fr,t,u,n):
    a=1.
    put(fr,'OĞLUM',540,1236,'subb',66,(255,255,255),a,'c',2,8,.8); put(fr,'SON SESLİ MESAJ · 03:46',540,1312,'lab',34,(190,205,215),a,'c',3,8,.8)
    wavebar(fr,t,250,1398,580,58,clamp((u-.15)/2.62),a)
# ---- S2: yanan gemi. klip karesi: patlama ~43
def gemi_fr(u): return lerp(2,43,u/2.08) if u<2.08 else min(94,43+(u-2.08)*24*.76)
def s_gemi(t,u,n):
    c=A('gemi',lambda:Clip('gemi')); sx,sy,r=shake(t,9,.8,2); h=hit(t,3.0+2.08,34,4.2,9); h0=hit(t,3.0,16,6,8)
    im=c.render(gemi_fr(u),zoom=1.06+.05*u/4.9,cx=.52,cy=.49,rot=r+h[2]+h0[2],sx=sx+h[0]+h0[0],sy=sy+h[1]+h0[1],sharp=.5)
    f0=math.exp(-u*17); fx=math.exp(-abs(u-2.12)*7)*(u>2.02)
    im=im*(1+.35*fx)+np.float32([.62,.84,1.12])*f0*1.7+np.float32([.06,.16,.34])*fx*.5
    im=add(im,_em(t,60,11),1.)
    if u>4.45: q=ss(4.45,4.9,u); im=cv2.GaussianBlur(im,(0,0),.5+9*q)*(1-.45*q)
    return finish(im,n,'teal',sat=1.06,con=.30,bloom=.55,thr=.6,vig=.6,streak=.5)
def _em(t,n,seed,**k):
    e=np.zeros((H,W,3),np.float32); embers(e,t,n,seed,**k); return e
ADLAR=[('YUSUF','TRABZON'),('MEHMET','KARABÜK'),('ALİ','SİVAS'),('EMRE','İZMİR'),('HASAN','KONYA'),('BURAK','ANKARA'),('MUSTAFA','ERZURUM'),('KEREM','DİYARBAKIR'),('ÖMER','ŞANLIURFA'),('CAN','ESKİŞEHİR'),('İBRAHİM','VAN'),('MURAT','SAMSUN'),('FATİH','KAYSERİ'),('OĞUZ','ANTALYA'),('SERKAN','EDİRNE'),('HALİL','GAZİANTEP'),('EREN','HATAY'),('TOLGA','ZONGULDAK'),('FURKAN','MALATYA'),('UMUT','RİZE'),('KAAN','BURSA'),('BARAN','MARDİN'),('DENİZ','ÇANAKKALE')]
# ---- S3: 23 isim, kara suyun ustunde
def s_isim(t,u,n):
    c=A('gemi',lambda:Clip('gemi')); fr0=76+u*24*.24; k=eio(u/3.2)
    im=c.render(fr0,zoom=1.5+.16*k,cx=.45,cy=.77,sharp=.2); im=cv2.GaussianBlur(im,(0,0),7); im=im*.62
    im=add(im,_em(t,90,21,speed=.7,size=1.25),.9)
    im=im*(1-ss(2.70,2.93,u)); return finish(im,n,'teal',sat=.95,con=.25,bloom=.5,thr=.4,vig=.85)
def s_isim_ui(fr,t,u,n):
    y0,dy=338,46.6
    for i,(ad,il) in enumerate(ADLAR):
        a=ss(.02+i*.058,.02+i*.058+.16,u); o=ss(2.35+i*.012,2.95,u); y=y0+i*dy+(1-a)*10-o*0
        if a<=0: continue
        al=a*(1-ss(2.62,2.9,u)); hot=1-ss(.02+i*.058,.02+i*.058+.55,u); col=(255,int(lerp(236,170,hot)),int(lerp(224,90,hot)))
        put(fr,ad,524,y,'subb',43,col,al,'r',1.5,5,.8); put(fr,il,556,y+3,'lab',38,(168,182,190),al*.95,'l',1.5,5,.8)
        rect(fr,538,y+13,3,28,(214,40,40),al*.9)

def s_gemi_ui(fr,t,u,n):
    import shots4 as s4
    s4.cap(fr,80,1135,'03.47','KARADENİZ',ss(.42,.62,u)*(1-ss(2.02,2.10,u)))
