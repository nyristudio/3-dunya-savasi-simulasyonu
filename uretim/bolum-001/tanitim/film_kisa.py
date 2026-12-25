import sys; sys.path[:0]=['/home/claude/ww3/engine','/home/claude/ww3/kisa']
from fx import *
from fx import _grid
import shots1 as s1, shots3 as s3, shots4 as s4, shots5 as s5
from shots4 import A
from shots5 import water,glint
from tlk import CUT,END,VO,at
T0=dict(CUT); ORD=[k for k,_ in CUT]; NXT={k:(CUT[i+1][1] if i+1<len(CUT) else END) for i,(k,_) in enumerate(CUT)}
W_=(255,255,255); AC=(255,206,120); RD=(255,96,82); KR=(226,48,42); MV=(36,104,196)
# ---------------- yakin planlar (ayni kaynaklardan yeni kadraj)
def kapat_yakin(t,u,n):   # yalniz gemi: "tek basinasin"
    P_=A('kapat',lambda:Plate('kapat')); k=u/2.4; h=hit(t,T0['a2'],15,7,9); sx,sy,r=shake(t,7,.6,14); wf,o=water('kapat',.572,t,9)
    im,d=P_.render(zoom=1.92+.24*eio(k*.9+.05),cx=.475+.012*k,cy=.515-.004*k,rot=r+h[2],sx=sx+h[0],sy=sy+h[1],ox=lerp(-18,20,k),z=.045*k,f=.15,warp=wf); im=glint(im,o,.3)
    im=im*np.float32([.95,.90,.90]); hot=np.clip(im[:,:,2]-np.maximum(im[:,:,0],im[:,:,1])-.10,0,1); im+=(hot*1.3*(math.sin(t*2*math.pi*2)>0))[:,:,None]*np.float32([.2,.2,1.1])
    fg=up(fog(t,W//4,H//4,1.4,40,-6,43)); im=im*(1-.20*fg[:,:,None])+.05*fg[:,:,None]; rain(im,t,170,6,.06,.10); im+=np.float32([.7,.8,1.])*math.exp(-u*16)*.35
    return finish(im,n,'cold',sat=1.02,con=.32,bloom=.5,thr=.5,vig=.7,streak=.5)
def ac_yakin(t,u,n):      # camiler, yalilar, ucak gemisinin pruvasi: "Istanbul'un ortasindan"
    P_=A('ac2',lambda:Plate('ac2')); k=u/2.9; h=hit(t,T0['b2'],12,7,9); sx,sy,r=shake(t,6,.5,13); wf,o=water('ac2',.590,t,10,1.25)
    im,d=P_.render(zoom=1.62+.16*k,cx=.672-.018*k,cy=.497,rot=r+h[2],sx=sx+h[0],sy=sy+h[1],ox=lerp(-20,24,k),z=.07*k,f=.12,thick=.22,warp=wf); im=glint(im,o,.26)
    fg=up(fog(t,W//4,H//4,1.2,30,-4,37)); w=np.clip((.30-d)/.3,0,1); im=im*(1-(w*fg*.30)[:,:,None])+(w*fg*.30)[:,:,None]*np.float32([.50,.66,.84])
    im=s5.gulls(im,t+3,7,11); im=im*np.float32([.80,.82,.88])*(1-.10*k); im+=np.float32([.55,.75,1.])*math.exp(-u*14)*.30
    return finish(im,n,'warm',sat=1.0,con=.36,bloom=.36,thr=.62,vig=.7)
def masa_bak(t,u,n):      # herkes sana bakiyor, alarm isigi
    c=s4.A('masac',lambda:Clip('masa')); k=eio(.18+u/1.7); sx,sy,r=shake(t,6,.8,11); h=hit(t,T0['masa'],14,7,9)
    im=c.render(66+u*22,zoom=1.12+.42*k,cx=.5,cy=.50+.035*k,rot=r+h[2],sx=sx+h[0],sy=sy+h[1],sharp=.6); a=max(0,math.sin((t-T0['masa'])*2*math.pi*2-.2))**1.5
    im=im*(1-.28*a*np.float32([1,1,0]))+im*np.float32([0,.05,.9])*a*.75; im+=np.float32([.7,.8,1.])*math.exp(-u*16)*.35
    return finish(im,n,'cold',sat=1.04,con=.30,bloom=.45,thr=.5,vig=.8)
def koltuk(t,u,n):        # bos koltuk: seriye davet
    P_=s4.A('masa',lambda:Plate('masa')); k=eio(.12+u/3.2); h=hit(t,T0['koltuk'],10,7,9); sx,sy,r=shake(t,4,.5,10); im,d=P_.render(zoom=2.12+.36*k,cx=.5,cy=.560+.010*k,rot=r+h[2],sx=sx+h[0],sy=sy+h[1],z=.05*k,f=.05,thick=.25); im=s4.haze(im,t,d,.22)
    X,Y=_grid(W,H); v=np.exp(-(((X-540)/430)**2+((Y-1000)/760)**2)); im=im*(.40+.95*v)[:,:,None]; im+=np.float32([.7,.8,1.])*math.exp(-u*16)*.25
    return finish(im,n,'cold',sat=1.,con=.30,bloom=.45,thr=.45,vig=.85)
# ---------------- ikiye bolunmus kapi: ust yari KAPAT, alt yari AC
OA,OB=88,548; Y0,EG=1026,-.125
def yarim(k,tau,n): return s5.s_kapat(38.4+tau,tau,n) if k=='A' else s5.s_ac(42.6+tau,tau,n)
def kaydir(im,dy):  # im satirlarini dy kadar asagi tasi (tam sayi)
    o=np.zeros_like(im); dy=int(round(dy))
    if dy>=0: o[dy:]=im[:H-dy] if dy else im
    else: o[:dy]=im[-dy:]
    return o
def kapi(back,t,tau,n,p):  # p: 0 kapali, 1 acik
    a=kaydir(yarim('A',tau,n),-OA-p*1180); b=kaydir(yarim('B',tau,n),OB+p*1080); X,Y=_grid(W,H); ln=Y0+EG*(X-540)
    ma=np.clip(ln-p*1180-Y+.5,0,1)[:,:,None]; mb=np.clip(Y-(ln+p*1080)+.5,0,1)[:,:,None]
    dA=np.abs(Y-(ln-p*1180)); dB=np.abs(Y-(ln+p*1080)); a=a.astype(np.float32); b=b.astype(np.float32)
    a*=(1-.50*np.exp(-np.clip(ln-p*1180-Y,0,None)/210))[:,:,None]; b*=(1-.42*np.exp(-np.clip(Y-ln-p*1080,0,None)/190))[:,:,None]
    if back is None: o=a*ma+b*(1-ma)
    else: o=back.astype(np.float32); o=o*(1-ma)+a*ma; o=o*(1-mb)+b*mb
    pu=1+.35*math.exp(-(t%1)*6); g=np.exp(-dA/26)[:,:,None]*np.float32(KR[::-1])*(Y<=ln-p*1180+3)[:,:,None]*.95+np.exp(-dB/26)[:,:,None]*np.float32(MV[::-1])*(Y>=ln+p*1080-3)[:,:,None]*1.1
    o+=g*pu; o+=((np.exp(-(dA/3.0)**2)+(np.exp(-(dB/3.0)**2) if p>.002 else 0))*235)[:,:,None]; return np.clip(o,0,255).astype(np.uint8)
def fit(s,w,k='big'):
    z=300
    for _ in range(12):
        q=font(k,int(z)).getlength(s); z*=w/q
        if abs(w/q-1)<.004: break
    return int(z)
def blok(fr,rows,y,a,zoom=1.,w=930):   # esit genislikte satirlar, afis gibi
    for s,ww in rows:
        z=int(fit(s,ww)*zoom); f=font('big',z); asc=f.getbbox('H')[1]; hh=f.getbbox('H')[3]-asc; tp=min(0,f.getbbox('Ü' if 'Ü' in s or 'İ' in s or 'Ö' in s else 'H')[1]-asc); y+=-tp*.86
        put(fr,s,540,y-asc,'big',z,W_,a,'c',0,14,.92); y+=hh+30*zoom
    return y
def kutu(fr,x,y,let,ttl,col,a,w,anc='l'):
    if a<=0: return
    h=124; w=int(118+font('big',84).getlength(ttl)+len(ttl)+26); x0=x if anc=='l' else x-w; rect(fr,x0,y,w,h,col,.97*a); put(fr,let,x0+60,y-18,'big',138,W_,a,'c',0,3,.35); put(fr,ttl,x0+118,y+12,'big',84,W_,a,'l',1,3,.35)
def kutular(fr,p=0.,dx=0.,dy=0.): kutu(fr,52+dx,Y0-98-p*1180+dy,'A','BOĞAZI KAPAT',KR,clamp((Y0-98-p*1180-400)/170),0); kutu(fr,948+dx,Y0+34+p*1080+dy,'B','BOĞAZI AÇ',MV,1.,0,'r')
# ---------------- ust serit: simulasyon ibaresi + geri sayim
def ust(fr,t):
    b=.45+.55*((t%1)<.55); o=np.zeros((20,20,4),np.float32); yy,xx=np.mgrid[0:20,0:20]; m=np.clip(8.5-np.hypot(xx-9.5,yy-9.5),0,1).astype(np.float32); o[:,:,2]=m*236; o[:,:,1]=m*54; o[:,:,0]=m*48; o[:,:,3]=m; blit(fr,o,62,269,.92*b)
    put(fr,'SİMÜLASYON',92,258,'subb',33,W_,.92,'l',3,5,.75); put(fr,'KOMUTA SENDE',1018,258,'lab',33,(235,240,244),.86,'r',2,5,.75)
    left=max(0,math.ceil(20-t-1e-6)); ph=t%1; hot=left<=5; col=RD if hot else (255,206,120) if left<=10 else W_; z=int(112*(1+(.16 if hot else .07)*math.exp(-ph*10)))
    if t>=21 or t>=20 and (t*4)%2>=1: return
    s='00:%02d'%left; f=font('big',z); cw=max(f.getlength(c) for c in '0123456789')+3; co=f.getlength(':')+8; tot=4*cw+co; x=540-tot/2; y=314-z*.60; put(fr,'KARAR SÜRESİ',540,214,'subb',31,W_,.92,'c',3,6,.8)
    for c in s: w=co if c==':' else cw; put(fr,c,x+w/2,y-(z*.05 if c==':' else 0),'big',z,col,1.,'c',0,10,.85); x+=w
    q=clamp(1-t/20); rect(fr,540-150,382,300,5,W_,.22); rect(fr,540-150,382,300*q,5,col,.95)
def L(a,b,*rows,y=1440,it=False,sz=68): return dict(a=a,b=b,y=y,rows=rows,it=it,sz=sz)
a_=lambda i,x: at(i,x)
SUB=[
 L(1.88,4.22,[('İki',a_(1,6.37),W_),('donanma,',a_(1,6.60),W_)],[('aynı',a_(1,7.12),W_),('kapıya',a_(1,7.62),AC),('dayandı.',a_(1,8.04),W_)],y=1376,sz=74),
 L(5.52,7.72,[('İki',a_(3,1.555),W_),('süper',a_(3,1.74),AC),('güce',a_(3,2.16),AC),('karşı',a_(3,2.40),W_)],[('tek',a_(3,2.68),W_),('başınasın.',a_(3,2.98),W_)],y=1370,sz=72),
 L(8.74,9.74,[('Müttefikin',a_(5,5.26),AC),('olur.',a_(5,5.88),W_)],y=1370,sz=72),
 L(9.80,12.46,[('Ama',a_(6,6.63),W_),('savaş,',a_(6,6.86),RD)],[("İstanbul'un",a_(6,7.36),AC),('ortasından',a_(6,8.14),W_),('geçer.',a_(6,8.68),W_)],y=1370,sz=72),
 L(12.58,13.72,[('Ama',a_(7,16.19),W_),('acele',a_(7,16.42),RD),('et.',a_(7,16.80),RD)],y=1400,sz=104),
 L(13.80,15.74,[('Çünkü',a_(8,17.36),W_),('batan',a_(8,17.66),AC),('gemi',a_(8,18.08),AC)],[('az',a_(8,18.64),W_),('önce',a_(8,18.80),W_),('radarda…',a_(8,19.04),W_)],y=1410,sz=72),
 L(15.75,16.72,[('yeniden',a_(8,19.46),RD),('belirdi.',a_(8,19.88),RD)],y=1430,sz=88),
 L(21.0,23.2,[('Çünkü',a_(10,24.80),W_),('o',a_(10,25.11),W_),('koltuk…',a_(10,25.32),AC),('senin.',a_(10,26.39),AC)],y=1452,sz=92),
 L(18.10,19.86,[('“Anne…',a_(9,3.84),W_),('ben',a_(9,4.80),AC),('geldim.”',a_(9,5.03),AC)],y=1440,it=True,sz=86)]
def subs(fr,t):
    for s in SUB:
        if not s['a']<=t<s['b']: continue
        k='it' if s['it'] else 'subb'; f=font(k,s['sz']); sp=f.getlength(' ')*1.1; o=1-ss(s['b']-.08,s['b'],t); y=s['y']
        for r in s['rows']:
            ws=[f.getlength(w) for w,_,_ in r]; x=540-(sum(ws)+sp*(len(r)-1))/2
            for (w,a,c),wd in zip(r,ws):
                q=ss(a-.05,a+.07,t); put(fr,w,x,y+8*(1-q),k,s['sz'],c,q*o,'l',0,10,.95); x+=wd+sp
            y+=int(s['sz']*1.12)
# ---------------- sahneler
HS,HV=17.45,1.24   # harita: kaynak ani, hiz
def harita(t,n): ts=HS+(t-T0['harita'])*HV; return s3.s_harita(ts,ts-14.55,n)
def harita_ui(fr,t):
    c,u,k2=s3._a['hl']; v=t-T0['harita']; a=ss(-.1,.05,v)*(1-ss(.85,1.15,v)); x,y=c['n']; put(fr,'KUZEY',clamp(x,250,830),clamp(y,430,760)-50,'big',118,(255,86,66),a,'c',6,14,.75); x,y=c['w']; put(fr,'BATI',clamp(x,230,830),clamp(y,900,1200)-50,'big',118,(96,178,255),a,'c',6,14,.75)
    q=ss(1.35,1.60,v)
    if q>0: x,y=c['i']; put(fr,'İSTANBUL BOĞAZI',540,clamp(y+190,300,1180),'big',104,(255,214,150),q,'c',3,14,.9)
def acilis_yazi(fr,t):
    o=1-ss(1.46,1.60,t)
    if o<=0: return
    z=1+.05*math.exp(-t*9)+.10*ss(1.42,1.62,t); blok(fr,[("TÜRKİYE'Yİ",840),('SEN YÖNETİYORSUN',840)],438,o,z)
def frame(n):
    t=n/FPS; k=[q for q in ORD if T0[q]<=t+1e-6][-1]; u=t-T0[k]
    if k=='bol' or t<1.95 and k=='harita':
        p=clamp((t-1.50)/.40)**2.0; back=harita(t,n) if p>0 else None; fr=kapi(back,t,1.9+t,n,p)
        if k=='harita': harita_ui(fr,t)
        kutular(fr,p); acilis_yazi(fr,t)
    elif k=='harita': fr=harita(t,n); harita_ui(fr,t); dark(fr,1290,1610,.45)
    elif k=='a1': fr=s5.s_kapat(38.4+u,u,n); dark(fr,1130,1600,.45); s5.card(fr,80,1190,'A','BOĞAZI KAPAT',ss(.04,.20,u))
    elif k=='a2': fr=kapat_yakin(t,u,n); dark(fr,1130,1640,.55); s5.card(fr,80,1190,'A','BOĞAZI KAPAT',1.)
    elif k=='b1': fr=s5.s_ac(42.6+u,u,n); dark(fr,1130,1600,.45); s5.card(fr,80,1190,'B','BOĞAZI AÇ',ss(.04,.20,u),col=MV)
    elif k=='b2': fr=ac_yakin(t,u,n); dark(fr,1130,1660,.55); s5.card(fr,80,1190,'B','BOĞAZI AÇ',1.,col=MV)
    elif k=='masa': fr=masa_bak(t,u,n); dark(fr,1300,1620,.35)
    elif k=='radar': v=.62+u; fr=s5.s_radar(54.6+v,v,n); s5.s_radar_ui(fr,54.6+v,v,n)
    elif k=='hayalet': v=.66+u*1.1; fr=cv2.convertScaleAbs(s5.s_hayalet(58.3+v,v,n),alpha=1.22)
    elif k=='telefon': v=.05+u; fr=s5.s_telefon(60.55+v,v,n)
    elif k=='anne':
        v=.10+u*1.06; fr=s5.s_anne2(62.0+v,v,n); subs(fr,t)
        if t>=19.79: p=clamp((20-t)/.21)**.6; fr=kapi(fr,t,.9-(20-t),n,p); kutular(fr,p)
        ust(fr,t); return fr
    elif k=='son':
        h=hit(t,20.0,26,7,10); fr=kapi(None,t,.9+u,n,0.); fr=cv2.warpAffine(fr,np.float32([[1.02,0,-10.8+h[0]*.6],[0,1.02,-19.2+h[1]*.6]]),(W,H),borderMode=cv2.BORDER_REPLICATE) if u<.7 else fr
        kutular(fr,0.,h[0]*.6,h[1]*.6); blok(fr,[('KARARIN NE?',880)],470,ss(0,.08,u),1+.10*math.exp(-u*12))
    elif k=='koltuk':
        fr=koltuk(t,u,n); dark(fr,1330,1640,.5); dark(fr,330,850,.42); q1,q2=ss(.08,.22,u),ss(.30,.44,u); z=fit('1. BÖLÜM YAYINDA',760); f=font('big',z); b=f.getbbox('H'); put(fr,'1. BÖLÜM YAYINDA',540,470-b[1]+14*(1-q1),'big',z,W_,q1,'c',0,14,.92)
        z2=fit('@komutasende.tr',900); f2=font('big',z2); put(fr,'@komutasende.tr',540,470+(b[3]-b[1])+44-f2.getbbox('k')[1]+14*(1-q2),'big',z2,AC,q2,'c',0,14,.92)
    subs(fr,t); ust(fr,t); return fr
if __name__=='__main__':   # on izleme kareleri
    import time
    for a in sys.argv[1:]: t=time.time(); f=frame(int(round(float(a)*FPS))); cv2.imwrite(f'/home/claude/ww3/kisa/bak/k_{float(a):05.2f}.png',f); print(a,round(time.time()-t,1),flush=True)
